"""Database setup for the Course Service.

The Course Service exclusively owns ``courses.db``, including the
``courses`` and ``course_selections`` tables. It never accesses the
User Service's ``users.db``.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DEFAULT_DATABASE_URL = "sqlite:///./courses.db"
DATABASE_URL_ENV_VAR = "COURSE_SERVICE_DATABASE_URL"

# Initial sample courses.
SAMPLE_COURSES = [
    {
        "course_code": "SWE-501",
        "title": "Advanced Software Engineering",
        "instructor": "Dr. Majid Aboutalebi",
        "credits": 3,
    },
    {
        "course_code": "SWA-502",
        "title": "Software Architecture",
        "instructor": "Dr. Alireza Azimi",
        "credits": 3,
    },
    {
        "course_code": "DBS-503",
        "title": "Database Systems",
        "instructor": "Dr. Kimia Kalantari",
        "credits": 3,
    },
    {
        "course_code": "DST-504",
        "title": "Distributed Systems",
        "instructor": "Dr. Majid Aboutalebi",
        "credits": 3,
    },
    {
        "course_code": "NET-505",
        "title": "Computer Networks",
        "instructor": "Dr. Akbari",
        "credits": 3,
    },
        {
        "course_code": "NET-506",
        "title": "Patterns In Software Engineering",
        "instructor": "Dr. Majid Aboutalebi",
        "credits": 3,
    },
]


class Base(DeclarativeBase):
    pass


def get_database_url() -> str:
    return os.environ.get(DATABASE_URL_ENV_VAR, DEFAULT_DATABASE_URL)


def create_db_engine(database_url: str) -> Engine:
    return create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db(engine: Engine) -> None:
    """Create tables if they do not exist."""
    from . import models  # noqa: F401  (register tables on Base.metadata)

    Base.metadata.create_all(engine)


def seed_database(session: Session) -> None:
    """Insert sample courses once; safe to call on every restart."""
    from .models import Course

    for sample in SAMPLE_COURSES:
        existing = (
            session.query(Course)
            .filter_by(course_code=sample["course_code"])
            .first()
        )
        if existing is None:
            session.add(Course(**sample))
    session.commit()
