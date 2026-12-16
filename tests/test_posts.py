import unittest
from datetime import datetime

from app import create_app, db
from app.posts.models import Category, Post, Tag
from app.users.models import User


class PostCRUDTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.user1 = User(username="student", email="student@example.test")
        self.user1.set_password("test-password")
        self.user2 = User(username="second", email="second@example.test")
        self.user2.set_password("test-password")
        self.tags = [Tag(name=name) for name in ("Tech", "Art", "Science")]
        db.session.add_all([self.user1, self.user2, *self.tags])
        db.session.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def add_post(self, title="Test post", **kwargs):
        post = Post(
            title=title,
            content=kwargs.pop("content", "Test content"),
            posted=kwargs.pop("posted", datetime(2026, 12, 3, 12, 0)),
            category=kwargs.pop("category", Category.TECH),
            user=kwargs.pop("user", self.user1),
            tags=kwargs.pop("tags", []),
            **kwargs,
        )
        db.session.add(post)
        db.session.commit()
        return post

    def form_data(self, **overrides):
        data = {
            "title": "Created from form",
            "content": "A complete post created with Flask-WTF.",
            "enabled": "y",
            "publish_date": "2026-12-03T14:30",
            "category": "TECH",
            "author_id": str(self.user1.id),
            "tags": [],
        }
        data.update(overrides)
        return data

    def test_create_post_saves_selected_author_and_tags(self):
        response = self.client.post(
            "/post/create",
            data=self.form_data(
                author_id=str(self.user2.id),
                tags=[str(self.tags[0].id), str(self.tags[1].id)],
            ),
        )

        self.assertEqual(response.status_code, 302)
        post = db.session.scalar(db.select(Post).filter_by(title="Created from form"))
        self.assertIsNotNone(post)
        self.assertEqual(post.user, self.user2)
        self.assertEqual({tag.name for tag in post.tags}, {"Tech", "Art"})
        self.assertEqual(post.category, Category.TECH)
        self.assertTrue(post.is_active)

    def test_post_form_loads_authors_and_tags_from_database(self):
        response = self.client.get("/post/create")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"student", response.data)
        self.assertIn(b"second", response.data)
        self.assertIn(b"Science", response.data)

    def test_create_post_validates_required_fields(self):
        response = self.client.post(
            "/post/create", data=self.form_data(title="", content="")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Post.id))), 0)

    def test_list_shows_only_active_posts_in_descending_date_order(self):
        self.add_post("Older", posted=datetime(2026, 1, 1))
        self.add_post("Newest", posted=datetime(2026, 12, 1))
        self.add_post("Hidden", is_active=False)

        response = self.client.get("/post")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Hidden", page)
        self.assertLess(page.index("Newest"), page.index("Older"))

    def test_detail_displays_full_post(self):
        post = self.add_post("Detailed post", tags=[self.tags[0]])

        response = self.client.get(f"/post/{post.id}")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Detailed post", page)
        self.assertIn("Test content", page)
        self.assertIn("student", page)
        self.assertIn("Tech", page)
        self.assertIn("tech", page)

    def test_update_post_changes_database_values(self):
        post = self.add_post()

        response = self.client.post(
            f"/post/{post.id}/update",
            data=self.form_data(
                title="Updated title",
                content="Updated content",
                category="NEWS",
                publish_date="2026-11-20T10:15",
                author_id=str(self.user2.id),
                tags=[str(self.tags[2].id)],
            ),
        )

        self.assertEqual(response.status_code, 302)
        updated = db.session.get(Post, post.id)
        self.assertEqual(updated.title, "Updated title")
        self.assertEqual(updated.content, "Updated content")
        self.assertEqual(updated.category, Category.NEWS)
        self.assertEqual(updated.posted, datetime(2026, 11, 20, 10, 15))
        self.assertEqual(updated.user, self.user2)
        self.assertEqual([tag.name for tag in updated.tags], ["Science"])

    def test_update_form_contains_existing_values(self):
        post = self.add_post()

        response = self.client.get(f"/post/{post.id}/update")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Test post", page)
        self.assertIn("2026-12-03T12:00", page)

    def test_delete_requires_confirmation_then_removes_post(self):
        post = self.add_post("Post to delete")

        confirmation = self.client.get(f"/post/{post.id}/delete")
        self.assertEqual(confirmation.status_code, 200)
        self.assertIn("Post to delete", confirmation.get_data(as_text=True))
        self.assertIsNotNone(db.session.get(Post, post.id))

        response = self.client.post(f"/post/{post.id}/delete")

        self.assertEqual(response.status_code, 302)
        self.assertIsNone(db.session.get(Post, post.id))

    def test_missing_post_uses_custom_404_page(self):
        response = self.client.get("/post/999")

        self.assertEqual(response.status_code, 404)
        self.assertIn("Сторінку не знайдено", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
