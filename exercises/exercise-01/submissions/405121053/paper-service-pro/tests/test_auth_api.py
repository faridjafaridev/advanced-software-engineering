from tests.conftest import login


def test_register_login_me(client):
    headers = login(client)
    r = client.get("/api/v1/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == "ali@example.com"
    assert "password" not in r.text  # never leak hashes


def test_duplicate_email_conflict(client):
    login(client)
    r = client.post("/api/v1/auth/register",
                    json={"email": "ALI@example.com", "password": "another-pass-1"})
    assert r.status_code == 409


def test_wrong_password_401(client):
    login(client)
    r = client.post("/api/v1/auth/login",
                    data={"username": "ali@example.com", "password": "wrong-password"})
    assert r.status_code == 401


def test_weak_password_422(client):
    r = client.post("/api/v1/auth/register", json={"email": "a@b.com", "password": "123"})
    assert r.status_code == 422


def test_invalid_token_401(client):
    r = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401
