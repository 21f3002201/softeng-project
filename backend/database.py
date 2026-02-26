"""
Database Configuration Module
==================================================
This file

"""

from sqlmodel import Session, create_engine

from config import config

DATABASE_URL = config.get("DATABASE_URL")
if DATABASE_URL is None:
    raise ValueError("DATABASE_URL is not set in the configuration")
engine = create_engine(DATABASE_URL)


def get_session():
    with Session(engine) as session:
        yield session
