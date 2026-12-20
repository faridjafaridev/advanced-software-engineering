import os

# Must be set BEFORE the app is imported (settings are cached).
os.environ["BCRYPT_ROUNDS"] = "4"          # fast hashing in tests
os.environ["DATABASE_URL"] = "sqlite://"   # never touch the real DB file

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.db import models  # noqa: E402, F401
from app.db.base import Base  # noqa: E402
from app.db.session import get_db, make_engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    """A TestClient wired to a fresh in-memory SQLite database for each test."""
    engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with Session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()


def login(client, email="ali@example.com", password="secret-pass-1") -> dict:
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def auth(client):
    return login(client)


PAPER = {
    "title": "Data Mining Survey",
    "abstract": "A survey of clustering methods",
    "authors": ["Ali", "Sara"],
    "year": 2024,
    "tags": ["ML", "Survey"],
}
