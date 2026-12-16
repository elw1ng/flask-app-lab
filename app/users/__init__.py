from flask import Blueprint

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/users",
    template_folder="templates/users",
)

from . import models, views  # noqa: F401, E402
