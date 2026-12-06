"""Tests for the Course Service.

Isolated unit tests: HTTP communication with the User Service is mocked.
Temporary SQLite database per test.
"""

import httpx
import pytest
from fastapi.testclient import TestClient

from course_service.main import create_app
from course_service.user_client import USER_SERVICE_TIMEOUT_SECONDS

# Fake tokens understood by the mocked User Service.
TOKEN_USER_1 = "token-user-1"
TOKEN_USER_2 = "token-user-2"
AUTH_1 = {"Authorization": f"Bearer {TOKEN_USER_1}"}
AUTH_2 = {"Authorization": f"Bearer {TOKEN_USER_2}"}


def fake_user_service_get(url, headers=None, timeout=None, **kwargs):
    """Mock httpx.get against the User Service /auth/verify endpoint."""
    assert url.endswith("/auth/verify")
    assert timeout == USER_SERVICE_TIMEOUT_SECONDS
    token = (headers or {}).get("Authorization", "").removeprefix("Bearer ")
    user_id = {TOKEN_USER_1: 1, TOKEN_USER_2: 2}.get(token)
    if user_id is None:
        return httpx.Response(401, json={"detail": "Invalid token"})
    return httpx.Response(200, json={"user_id": user_id})


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app(database_url=f"sqlite:///{(tmp_path / 'courses.db').as_posix()}")
    monkeypatch.setattr(httpx, "get", fake_user_service_get)
    with TestClient(app) as test_client:
        yield test_client


# ---------------- Health ----------------

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------------- Viewing courses (auth required) ----------------

def test_list_courses_with_valid_token(client):
    response = client.get("/courses", headers=AUTH_1)
    assert response.status_code == 200
    courses = response.json()
    assert len(courses) >= 5
    titles = {c["title"] for c in courses}
    assert "Advanced Software Engineering" in titles
    assert "Software Architecture" in titles
    assert "Database Systems" in titles
    assert "Distributed Systems" in titles
    assert "Computer Networks" in titles
    assert all(c["credits"] == 3 for c in courses)
    assert all({"id", "course_code", "title", "instructor", "credits"} <= c.keys() for c in courses)


def test_get_course_details(client):
    response = client.get("/courses/1", headers=AUTH_1)
    assert response.status_code == 200
    course = response.json()
    assert course["id"] == 1
    assert course["title"]
    assert course["course_code"]
    assert course["instructor"]
    assert course["credits"] == 3


def test_get_unknown_course_returns_404(client):
    assert client.get("/courses/9999", headers=AUTH_1).status_code == 404


# ---------------- Selecting courses ----------------

def test_select_course(client):
    response = client.post("/my-courses/1", headers=AUTH_1)
    assert response.status_code == 201
    selection = response.json()
    assert selection["user_id"] == 1
    assert selection["course_id"] == 1
    assert selection["selected_at"]


def test_select_unknown_course_returns_404(client):
    assert client.post("/my-courses/9999", headers=AUTH_1).status_code == 404


def test_prevent_duplicate_course_selection(client):
    assert client.post("/my-courses/1", headers=AUTH_1).status_code == 201
    assert client.post("/my-courses/1", headers=AUTH_1).status_code == 409
    # Still only one selection.
    assert len(client.get("/my-courses", headers=AUTH_1).json()) == 1


def test_selected_courses_are_per_student(client):
    client.post("/my-courses/1", headers=AUTH_1)
    client.post("/my-courses/2", headers=AUTH_1)
    client.post("/my-courses/1", headers=AUTH_2)  # same course, other student: allowed

    mine = client.get("/my-courses", headers=AUTH_1).json()
    assert {c["id"] for c in mine} == {1, 2}

    other = client.get("/my-courses", headers=AUTH_2).json()
    assert {c["id"] for c in other} == {1}


def test_view_only_current_students_selected_courses(client):
    client.post("/my-courses/3", headers=AUTH_1)
    assert client.get("/my-courses", headers=AUTH_2).json() == []


# ---------------- Removing courses ----------------

def test_remove_selected_course(client):
    client.post("/my-courses/1", headers=AUTH_1)
    response = client.delete("/my-courses/1", headers=AUTH_1)
    assert response.status_code == 204
    assert client.get("/my-courses", headers=AUTH_1).json() == []


def test_prevent_one_student_from_removing_anothers_selection(client):
    client.post("/my-courses/1", headers=AUTH_1)
    # Student 2 tries to remove student 1's selection.
    assert client.delete("/my-courses/1", headers=AUTH_2).status_code == 404
    # Student 1's selection is untouched.
    assert len(client.get("/my-courses", headers=AUTH_1).json()) == 1


def test_remove_unknown_selection_returns_404(client):
    assert client.delete("/my-courses/1", headers=AUTH_1).status_code == 404


# ---------------- Authentication ----------------

def test_missing_token_returns_401(client):
    assert client.get("/courses").status_code == 401
    assert client.get("/courses/1").status_code == 401
    assert client.get("/my-courses").status_code == 401
    assert client.post("/my-courses/1").status_code == 401
    assert client.delete("/my-courses/1").status_code == 401


def test_invalid_token_returns_401(client):
    bad = {"Authorization": "Bearer invalid-token"}
    assert client.get("/courses", headers=bad).status_code == 401
    assert client.get("/my-courses", headers=bad).status_code == 401


def test_user_service_returns_401_propagated(client, monkeypatch):
    def unauthorized(url, headers=None, timeout=None, **kwargs):
        return httpx.Response(401, json={"detail": "Invalid token"})

    monkeypatch.setattr(httpx, "get", unauthorized)
    assert client.get("/courses", headers=AUTH_1).status_code == 401


# ---------------- User Service unavailable ----------------

def test_user_service_connection_failure_returns_503(client, monkeypatch):
    def boom(url, headers=None, timeout=None, **kwargs):
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "get", boom)
    assert client.get("/courses", headers=AUTH_1).status_code == 503
    assert client.get("/my-courses", headers=AUTH_1).status_code == 503


def test_user_service_timeout_returns_503(client, monkeypatch):
    def slow(url, headers=None, timeout=None, **kwargs):
        raise httpx.TimeoutException("timed out")

    monkeypatch.setattr(httpx, "get", slow)
    assert client.get("/courses", headers=AUTH_1).status_code == 503
    assert client.post("/my-courses/1", headers=AUTH_1).status_code == 503


def test_user_service_error_returns_503(client, monkeypatch):
    def server_error(url, headers=None, timeout=None, **kwargs):
        return httpx.Response(500, json={"detail": "oops"})

    monkeypatch.setattr(httpx, "get", server_error)
    assert client.get("/courses", headers=AUTH_1).status_code == 503
