from flask import Blueprint


post_bp = Blueprint(
    "posts",
    __name__,
    url_prefix="/post",
    template_folder="templates",
    static_folder="static",
    static_url_path="/post/static",
)

from . import models, views  # noqa: F401, E402
