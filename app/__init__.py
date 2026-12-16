import os

from flask import Flask, render_template
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from .config import config


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": 'ix_%(column_0_label)s',
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
    })


db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(config_name="default"):
    app = Flask(__name__)
    app.config.from_object(config.get(config_name, config["default"]))
    app.instance_path and os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    from .posts import post_bp
    from .products import products_bp
    from .users import users_bp
    from .views import contacts, home, main, main_bp, resume

    app.register_blueprint(main_bp)
    # Keep the endpoint names used by the previous labs available.
    app.add_url_rule("/", endpoint="main", view_func=main)
    app.add_url_rule("/homepage", endpoint="home", view_func=home)
    app.add_url_rule("/resume", endpoint="resume", view_func=resume)
    app.add_url_rule(
        "/contacts", endpoint="contacts", view_func=contacts, methods=["GET", "POST"]
    )
    app.register_blueprint(post_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(products_bp)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html", title="Сторінку не знайдено"), 404

    return app


app = create_app(os.environ.get("FLASK_CONFIG", "development"))
