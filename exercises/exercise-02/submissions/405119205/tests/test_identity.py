from datetime import timedelta

import jwt

from identity_service.database import db
from identity_service.models import (
    Account,
    PasswordResetToken,
    utc_now_naive,
)
from identity_service.security import hash_reset_token

ADMIN_REGISTRATION_KEY = "test-admin-registration-key"
PROVIDER_REGISTRATION_KEY = "test-provider-registration-key"


def customer_payload(**overrides):
    payload = {
        "full_name": "John Smith",
        "email": "john@example.com",
        "phone": "09120000000",
        "password": "Customer123!",
    }
    payload.update(overrides)
    return payload


def register_customer(client, **overrides):
    return client.post("/auth/register", json=customer_payload(**overrides))


def register_admin(client, key=ADMIN_REGISTRATION_KEY, **overrides):
    payload = {
        "full_name": "System Administrator",
        "email": "admin@example.com",
        "password": "Admin123!",
    }
    payload.update(overrides)
    headers = {"X-Admin-Registration-Key": key} if key is not None else {}
    return client.post("/auth/admin/register", json=payload, headers=headers)


def register_provider(client, key=PROVIDER_REGISTRATION_KEY, **overrides):
    payload = {
        "full_name": "Service Provider",
        "email": "provider@example.com",
        "phone": "09120000001",
        "password": "Provider123!",
    }
    payload.update(overrides)
    headers = {"X-Provider-Registration-Key": key} if key is not None else {}
    return client.post("/auth/provider/register", json=payload, headers=headers)


def login(client, email="john@example.com", password="Customer123!"):
    return client.post(
        "/auth/login", json={"email": email, "password": password}
    )


def capture_reset_emails(monkeypatch):
    sent = []

    def fake_send(account, raw_token):
        sent.append({"email": account.email, "token": raw_token})

    monkeypatch.setattr(
        "identity_service.email_service.send_password_reset_email", fake_send
    )
    return sent


def forgot_password(client, email="john@example.com"):
    return client.post("/auth/forgot-password", json={"email": email})


def reset_password(client, token, new_password="NewPassword123!"):
    return client.post(
        "/auth/reset-password",
        json={"token": token, "new_password": new_password},
    )


def verify(client, access_token):
    return client.get(
        "/auth/verify",
        headers={"Authorization": f"Bearer {access_token}"},
    )


def get_account(app, email):
    with app.app_context():
        return db.session.scalar(
            db.select(Account).where(Account.email == email)
        )


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def test_customer_registration_succeeds(identity_client):
    response = register_customer(identity_client)

    assert response.status_code == 201
    data = response.get_json()
    assert data["email"] == "john@example.com"
    assert data["role"] == "CUSTOMER"
    assert data["phone"] == "09120000000"
    assert "password_hash" not in data


def test_duplicate_email_registration_returns_409(identity_client):
    assert register_customer(identity_client).status_code == 201

    response = register_customer(
        identity_client, email="JOHN@Example.COM"
    )

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "EMAIL_ALREADY_REGISTERED"


def test_customer_role_cannot_be_set_by_client(
    identity_app, identity_client
):
    response = register_customer(identity_client, role="ADMIN")

    assert response.status_code == 201
    assert response.get_json()["role"] == "CUSTOMER"
    assert get_account(identity_app, "john@example.com").role == "CUSTOMER"


def test_admin_registration_succeeds_with_valid_key(identity_client):
    response = register_admin(identity_client)

    assert response.status_code == 201
    assert response.get_json()["role"] == "ADMIN"


def test_admin_registration_fails_with_invalid_key(identity_client):
    response = register_admin(identity_client, key="wrong-key")

    assert response.status_code == 401
    assert (
        response.get_json()["error"]["code"]
        == "ADMIN_REGISTRATION_UNAUTHORIZED"
    )


def test_admin_registration_denied_when_key_not_configured(
    identity_app, identity_client
):
    identity_app.config["ADMIN_REGISTRATION_KEY"] = ""

    response = register_admin(identity_client, key="any-key")

    assert response.status_code == 401


def test_provider_registration_succeeds_with_valid_key(identity_client):
    response = register_provider(identity_client)

    assert response.status_code == 201
    assert response.get_json()["role"] == "PROVIDER"


def test_provider_registration_fails_with_invalid_key(identity_client):
    response = register_provider(identity_client, key="wrong-key")

    assert response.status_code == 401
    assert (
        response.get_json()["error"]["code"]
        == "PROVIDER_REGISTRATION_UNAUTHORIZED"
    )


def test_customer_registration_requires_phone(identity_client):
    response = register_customer(identity_client, phone="")

    assert response.status_code == 422


def test_short_password_is_rejected(identity_client):
    response = register_customer(identity_client, password="short")

    assert response.status_code == 422


def test_password_is_stored_as_a_hash(identity_app, identity_client):
    register_customer(identity_client)

    account = get_account(identity_app, "john@example.com")
    assert account.password_hash != "Customer123!"
    assert "Customer123!" not in account.password_hash


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------


def test_customer_login_succeeds(identity_client):
    register_customer(identity_client)

    response = login(identity_client)

    assert response.status_code == 200
    data = response.get_json()
    assert data["token_type"] == "bearer"
    assert data["role"] == "CUSTOMER"
    assert data["access_token"]


def test_admin_login_succeeds(identity_client):
    register_admin(identity_client)

    response = login(
        identity_client, "admin@example.com", "Admin123!"
    )

    assert response.status_code == 200
    assert response.get_json()["role"] == "ADMIN"


def test_provider_login_succeeds(identity_client):
    register_provider(identity_client)

    response = login(
        identity_client, "provider@example.com", "Provider123!"
    )

    assert response.status_code == 200
    assert response.get_json()["role"] == "PROVIDER"


def test_invalid_login_credentials_return_401(identity_client):
    register_customer(identity_client)

    wrong_password = login(identity_client, password="WrongPassword1!")
    unknown_email = login(identity_client, email="nobody@example.com")

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert (
        wrong_password.get_json()["error"]["message"]
        == unknown_email.get_json()["error"]["message"]
    )


def test_access_token_contains_required_claims(identity_client):
    register_customer(identity_client)
    token = login(identity_client).get_json()["access_token"]

    claims = jwt.decode(token, options={"verify_signature": False})

    assert claims["sub"] == "1"
    assert claims["role"] == "CUSTOMER"
    assert claims["ver"] == 0
    assert claims["exp"] - claims["iat"] == 3600


# ---------------------------------------------------------------------------
# Forgot password and reset password
# ---------------------------------------------------------------------------


def test_forgot_password_does_not_reveal_account_existence(
    monkeypatch, identity_client
):
    capture_reset_emails(monkeypatch)
    register_customer(identity_client)

    existing = forgot_password(identity_client, "john@example.com")
    unknown = forgot_password(identity_client, "nobody@example.com")

    assert existing.status_code == 200
    assert unknown.status_code == 200
    assert existing.get_json() == unknown.get_json()
    assert "token" not in existing.get_json()


def test_reset_token_expires_after_30_minutes(
    monkeypatch, identity_app, identity_client
):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    forgot_password(identity_client)
    token = sent[0]["token"]

    with identity_app.app_context():
        row = db.session.scalar(
            db.select(PasswordResetToken).where(
                PasswordResetToken.token_hash == hash_reset_token(token)
            )
        )
        assert row is not None
        assert row.expires_at <= utc_now_naive() + timedelta(minutes=31)
        row.expires_at = utc_now_naive() - timedelta(seconds=1)
        db.session.commit()

    response = reset_password(identity_client, token)

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "INVALID_RESET_TOKEN"


def test_reset_token_cannot_be_reused(
    monkeypatch, identity_client
):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    forgot_password(identity_client)
    token = sent[0]["token"]

    first = reset_password(identity_client, token)
    second = reset_password(identity_client, token, "Another123!")

    assert first.status_code == 200
    assert second.status_code == 400


def test_new_forgot_password_invalidates_previous_tokens(
    monkeypatch, identity_client
):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    forgot_password(identity_client)
    first_token = sent[0]["token"]
    forgot_password(identity_client)
    second_token = sent[1]["token"]

    old = reset_password(identity_client, first_token)
    new = reset_password(identity_client, second_token)

    assert old.status_code == 400
    assert new.status_code == 200


def test_successful_password_reset_invalidates_previous_jwts(
    monkeypatch, identity_client
):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    old_token = login(identity_client).get_json()["access_token"]
    assert verify(identity_client, old_token).status_code == 200

    forgot_password(identity_client)
    assert reset_password(identity_client, sent[0]["token"]).status_code == 200

    response = verify(identity_client, old_token)
    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "TOKEN_REVOKED"


def test_login_works_with_the_new_password(
    monkeypatch, identity_client
):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    forgot_password(identity_client)
    reset_password(identity_client, sent[0]["token"], "NewPassword123!")

    response = login(identity_client, password="NewPassword123!")

    assert response.status_code == 200


def test_old_password_no_longer_works(monkeypatch, identity_client):
    sent = capture_reset_emails(monkeypatch)
    register_customer(identity_client)
    forgot_password(identity_client)
    reset_password(identity_client, sent[0]["token"], "NewPassword123!")

    response = login(identity_client, password="Customer123!")

    assert response.status_code == 401


# ---------------------------------------------------------------------------
# JWT verification
# ---------------------------------------------------------------------------


def test_jwt_verification_returns_account_id_and_role(identity_client):
    register_customer(identity_client)
    token = login(identity_client).get_json()["access_token"]

    response = verify(identity_client, token)

    assert response.status_code == 200
    data = response.get_json()
    assert data["account_id"] == 1
    assert data["role"] == "CUSTOMER"
    assert data["full_name"] == "John Smith"
    assert data["phone"] == "09120000000"
    assert "password_hash" not in data


def test_jwt_verification_rejects_missing_token(identity_client):
    response = identity_client.get("/auth/verify")

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "TOKEN_MISSING"


def test_jwt_verification_rejects_invalid_token(identity_client):
    response = verify(identity_client, "not-a-real-jwt")

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "TOKEN_INVALID"
