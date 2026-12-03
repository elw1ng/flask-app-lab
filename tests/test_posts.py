import unittest
from datetime import datetime

from app import create_app, db
from app.posts.models import Category, Post


class PostCRUDTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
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
        }
        data.update(overrides)
        return data

    def test_create_post_and_session_author(self):
        with self.client.session_transaction() as session:
            session["username"] = "student"

        response = self.client.post("/post/create", data=self.form_data())

        self.assertEqual(response.status_code, 302)
        post = db.session.scalar(db.select(Post).filter_by(title="Created from form"))
        self.assertIsNotNone(post)
        self.assertEqual(post.author, "student")
        self.assertEqual(post.category, Category.TECH)
        self.assertTrue(post.is_active)

    def test_create_post_defaults_to_anonymous_author(self):
        response = self.client.post("/post/create", data=self.form_data())

        self.assertEqual(response.status_code, 302)
        post = db.session.scalar(db.select(Post))
        self.assertEqual(post.author, "Anonymous")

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
        post = self.add_post("Detailed post", author="student")

        response = self.client.get(f"/post/{post.id}")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Detailed post", page)
        self.assertIn("Test content", page)
        self.assertIn("student", page)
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
            ),
        )

        self.assertEqual(response.status_code, 302)
        updated = db.session.get(Post, post.id)
        self.assertEqual(updated.title, "Updated title")
        self.assertEqual(updated.content, "Updated content")
        self.assertEqual(updated.category, Category.NEWS)
        self.assertEqual(updated.posted, datetime(2026, 11, 20, 10, 15))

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
