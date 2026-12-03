from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length

from .models import Category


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
    submit = SubmitField("Зберегти пост")


class DeletePostForm(FlaskForm):
    submit = SubmitField("Видалити")
