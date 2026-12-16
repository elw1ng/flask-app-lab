from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length

from app import db
from app.users.models import User

from .models import Category, Tag


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок", validators=[DataRequired(), Length(max=150)]
    )
    content = TextAreaField("Текст поста", validators=[DataRequired()])
    enabled = BooleanField("Опублікувати пост", default=True)
    publish_date = DateTimeLocalField(
        "Дата публікації",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now,
        validators=[DataRequired()],
    )
    category = SelectField(
        "Категорія",
        choices=[(item.name, item.value) for item in Category],
        validators=[DataRequired()],
    )
    author_id = SelectField("Автор", coerce=int, validators=[DataRequired()])
    tags = SelectMultipleField("Теги", coerce=int)
    submit = SubmitField("Зберегти пост")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.author_id.choices = [
            (user.id, user.username)
            for user in db.session.scalars(db.select(User).order_by(User.id))
        ]
        self.tags.choices = [
            (tag.id, tag.name)
            for tag in db.session.scalars(db.select(Tag).order_by(Tag.name))
        ]


class DeletePostForm(FlaskForm):
    submit = SubmitField("Видалити")
