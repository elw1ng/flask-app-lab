from flask import abort, flash, redirect, render_template, url_for
from sqlalchemy.orm import joinedload, selectinload

from app import db
from app.users.models import User

from . import post_bp
from .forms import DeletePostForm, PostForm
from .models import Category, Post, Tag


def _selected_tags(tag_ids):
    if not tag_ids:
        return []
    return db.session.scalars(
        db.select(Tag).where(Tag.id.in_(tag_ids)).order_by(Tag.name)
    ).all()


@post_bp.route("")
@post_bp.route("/")
def index():
    posts = db.session.scalars(
        db.select(Post)
        .where(Post.is_active.is_(True))
        .options(joinedload(Post.user), selectinload(Post.tags))
        .order_by(Post.posted.desc())
    ).all()
    return render_template("posts.html", title="Пости", posts=posts)


@post_bp.route("/create", methods=["GET", "POST"])
def create():
    form = PostForm()
    if form.validate_on_submit():
        user = db.session.get(User, form.author_id.data)
        if user is None:
            abort(400)
        post = Post(
            title=form.title.data.strip(),
            content=form.content.data.strip(),
            posted=form.publish_date.data,
            category=Category[form.category.data],
            is_active=form.enabled.data,
            user=user,
            tags=_selected_tags(form.tags.data),
        )
        db.session.add(post)
        db.session.commit()
        flash("Пост успішно додано.", "success")
        return redirect(url_for("posts.index"))

    if form.is_submitted():
        flash("Перевірте поля форми та виправте помилки.", "danger")
    return render_template(
        "add_post.html", title="Додати пост", heading="Додати пост", form=form
    )


@post_bp.route("/<int:post_id>")
def detail(post_id):
    post = db.session.scalar(
        db.select(Post)
        .where(Post.id == post_id)
        .options(joinedload(Post.user), selectinload(Post.tags))
    )
    if post is None:
        abort(404)
    return render_template("detail_post.html", title=post.title, post=post)


@post_bp.route("/<int:post_id>/update", methods=["GET", "POST"])
def update(post_id):
    post = db.get_or_404(Post, post_id)
    form = PostForm(obj=post)

    if form.validate_on_submit():
        user = db.session.get(User, form.author_id.data)
        if user is None:
            abort(400)
        post.title = form.title.data.strip()
        post.content = form.content.data.strip()
        post.posted = form.publish_date.data
        post.category = Category[form.category.data]
        post.is_active = form.enabled.data
        post.user = user
        post.tags = _selected_tags(form.tags.data)
        db.session.commit()
        flash("Пост успішно оновлено.", "success")
        return redirect(url_for("posts.detail", post_id=post.id))

    if form.is_submitted():
        flash("Перевірте поля форми та виправте помилки.", "danger")
    else:
        form.publish_date.data = post.posted
        form.enabled.data = post.is_active
        form.category.data = post.category.name
        form.author_id.data = post.user_id
        form.tags.data = [tag.id for tag in post.tags]

    return render_template(
        "add_post.html",
        title="Редагувати пост",
        heading="Редагувати пост",
        form=form,
        post=post,
    )


@post_bp.route("/<int:post_id>/delete", methods=["GET", "POST"])
def delete(post_id):
    post = db.get_or_404(Post, post_id)
    form = DeletePostForm()
    if form.validate_on_submit():
        db.session.delete(post)
        db.session.commit()
        flash("Пост успішно видалено.", "success")
        return redirect(url_for("posts.index"))

    return render_template(
        "delete_confirm.html", title="Видалити пост", post=post, form=form
    )
