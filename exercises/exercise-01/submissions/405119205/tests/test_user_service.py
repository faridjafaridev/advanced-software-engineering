"""Tests for the User Service (temporary SQLite database per test)."""

from datetime import datetime, timedelta, timezone

import jwt
from fastapi.testclient import TestClient

from user_service import security
from user_service.main import create_app

SAMPLE_STUDENT = {"student_number": "40123456", "password": "student123"}


def make_client(tmp_path) -> TestClient:
    app = create_app(database_url=f"sqlite:///{(tmp_path / 'users.db').as_posix()}")
    return TestClient(app)


def login(client: TestClient, credentials: dict | None = None):
    return client.post("/auth/login", json=credentials or SAMPLE_STUDENT)


def test_health(tmp_path):
    with make_client(tmp_path) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_successful_student_login(tmp_path):
    with make_client(tmp_path) as client:
        response = login(client)
        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert isinstance(body["access_token"], str) and body["access_token"]


def test_login_with_incorrect_password(tmp_path):
    with make_client(tmp_path) as client:
        response = login(client, {"student_number": "40123456", "password": "wrong"})
        assert response.status_code == 401


def test_login_with_unknown_student(tmp_path):
    with make_client(tmp_path) as client:
        response = login(client, {"student_number": "99999999", "password": "x"})
        assert response.status_code == 401


def test_jwt_structure_and_verification(tmp_path):
    with make_client(tmp_path) as client:
        token = login(client).json()["access_token"]

        # JWT payload: sub = user ID as string, exp present, signature valid.
        payload = jwt.decode(
            token, security.get_secret_key(), algorithms=[security.JWT_ALGORITHM]
        )
        assert isinstance(payload["sub"], str) and payload["sub"].isdigit()
        assert "exp" in payload

        response = client.get(
            "/auth/verify", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert response.json()["user_id"] == int(payload["sub"])


def test_verify_rejects_missing_token(tmp_path):
    with make_client(tmp_path) as client:
        assert client.get("/auth/verify").status_code == 401


def test_verify_rejects_invalid_token(tmp_path):
    with make_client(tmp_path) as client:
        response = client.get(
            "/auth/verify", headers={"Authorization": "Bearer not-a-valid-token"}
        )
        assert response.status_code == 401


def test_verify_rejects_expired_token(tmp_path):
    with make_client(tmp_path) as client:
        expired = jwt.encode(
            {
                "sub": "1",
                "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
            },
            security.get_secret_key(),
            algorithm=security.JWT_ALGORITHM,
        )
        response = client.get(
            "/auth/verify", headers={"Authorization": f"Bearer {expired}"}
        )
        assert response.status_code == 401


def test_verify_rejects_wrong_signature(tmp_path):
    with make_client(tmp_path) as client:
        forged = jwt.encode(
            {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
            "some-other-secret-key-with-enough-length",
            algorithm=security.JWT_ALGORITHM,
        )
        response = client.get(
            "/auth/verify", headers={"Authorization": f"Bearer {forged}"}
        )
        assert response.status_code == 401


def test_second_sample_student(tmp_path):
    with make_client(tmp_path) as client:
        response = login(
            client, {"student_number": "40123457", "password": "student456"}
        )
        assert response.status_code == 200


def test_no_registration_endpoint(tmp_path):
    with make_client(tmp_path) as client:
        assert client.post("/auth/register", json={}).status_code == 404
