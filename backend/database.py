from sqlmodel import SQLModel, Session, create_engine

from config import config
from models import Orders, Restaurants  # noqa: F401

DATABASE_URL = config.get("DATABASE_URL") or "sqlite:///./dev.db"
engine = create_engine(DATABASE_URL)

SQLModel.metadata.create_all(engine)


def _apply_sqlite_compat_migrations() -> None:
    if not DATABASE_URL.startswith("sqlite"):
        return

    with engine.begin() as connection:
        table_exists = connection.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='restaurants'"
        ).fetchone()
        if not table_exists:
            return

        columns = {
            row[1]
            for row in connection.exec_driver_sql("PRAGMA table_info(restaurants)").fetchall()
        }

        if "manager_name" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE restaurants ADD COLUMN manager_name TEXT"
            )

        if "manager_email" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE restaurants ADD COLUMN manager_email TEXT"
            )


_apply_sqlite_compat_migrations()


def get_session():
    with Session(engine) as session:
        yield session
