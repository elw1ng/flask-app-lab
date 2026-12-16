"""Compare lazy and eager loading for the Lab 8 Post relationships."""

import os
import sys
from pathlib import Path

os.environ["SQLALCHEMY_ECHO"] = "1"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import event, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app import app, db
from app.posts.models import Post


def run_query(label: str, eager: bool = False) -> None:
    select_count = 0

    def count_selects(connection, cursor, statement, parameters, context, executemany):
        nonlocal select_count
        if statement.lstrip().upper().startswith("SELECT"):
            select_count += 1

    with app.app_context():
        engine = db.engine
        event.listen(engine, "before_cursor_execute", count_selects)
        try:
            with Session(engine) as session:
                stmt = select(Post).order_by(Post.id.desc())
                if eager:
                    stmt = stmt.options(
                        joinedload(Post.user),
                        selectinload(Post.tags),
                    )

                posts = session.scalars(stmt).all()
                print(f"\n{label}")
                for post in posts:
                    print(
                        post.title,
                        post.user.username,
                        [tag.name for tag in post.tags],
                    )
                if len(posts) < 5:
                    print("Add at least five posts before comparing query counts.")
        finally:
            event.remove(engine, "before_cursor_execute", count_selects)

    print(f"SELECT statements: {select_count}")


if __name__ == "__main__":
    run_query("Without eager loading")
    run_query("With joinedload(Post.user) and selectinload(Post.tags)", eager=True)
