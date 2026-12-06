"""Database setup for the User Service.

The User Service exclusively owns ``users.db``. No other service may
read or write this database.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DEFAULT_DATABASE_URL = "sqlite:///./users.db"
DATABASE_URL_ENV_VAR = "USER_SERVICE_DATABASE_URL"

# Initial sample students. Passwords are hashed before storage.
SAMPLE_USERS = [
    {
        "student_number": "40123456",
        "full_name": "Behrad Mousavi",
        "password": "student123",
    },
    {
        "student_number": "40123457",
        "full_name": "Mohammad Javad Fazli",
        "password": "student456",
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
    """Insert sample students once; safe to call on every restart."""
    from .models import User
    from .security import hash_password

    for sample in SAMPLE_USERS:
        existing = (
            session.query(User)
            .filter_by(student_number=sample["student_number"])
            .first()
        )
        if existing is None:
            session.add(
                User(
                    student_number=sample["student_number"],
                    full_name=sample["full_name"],
                    password_hash=hash_password(sample["password"]),
                )
            )
    session.commit()
