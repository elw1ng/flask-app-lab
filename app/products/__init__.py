from flask import Blueprint

products_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/products",
    template_folder="templates/products",
)

from . import models  # noqa: F401, E402
from . import views  # noqa: F401, E402
