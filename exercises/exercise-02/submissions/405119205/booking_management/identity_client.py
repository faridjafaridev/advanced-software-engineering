import requests
from flask import current_app

VALID_ROLES = ("CUSTOMER", "ADMIN", "PROVIDER")


class IdentityError(Exception):
    """Base class for Identity & Access Service communication errors."""


class IdentityUnauthorized(IdentityError):
    """The Identity Service rejected the access token."""


class IdentityUnavailable(IdentityError):
    """The Identity Service could not be reached or returned bad data."""


def verify_token(token):
    """Verify a Bearer token through GET /auth/verify over HTTP.

    Booking Management never verifies JWT signatures locally and never
    sees the JWT signing secret.
    """
    base_url = current_app.config["IDENTITY_SERVICE_URL"].rstrip("/")
    url = f"{base_url}/auth/verify"
    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.get(url, headers=headers, timeout=3)
    except requests.RequestException as exc:
        raise IdentityUnavailable(
            "Identity & Access Service could not be reached."
        ) from exc

    if response.status_code == 401:
        raise IdentityUnauthorized("The access token is not valid.")
    if response.status_code != 200:
        raise IdentityUnavailable(
            "Identity & Access Service returned an unexpected response."
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise IdentityUnavailable(
            "Identity & Access Service returned invalid JSON."
        ) from exc

    if not isinstance(data, dict):
        raise IdentityUnavailable(
            "Identity & Access Service returned invalid data."
        )

    account_id = data.get("account_id")
    role = data.get("role")
    full_name = data.get("full_name")
    phone = data.get("phone")

    if not isinstance(account_id, int) or account_id <= 0:
        raise IdentityUnavailable(
            "Identity & Access Service returned an invalid account id."
        )
    if role not in VALID_ROLES:
        raise IdentityUnavailable(
            "Identity & Access Service returned an invalid role."
        )
    if not isinstance(full_name, str) or not full_name.strip():
        raise IdentityUnavailable(
            "Identity & Access Service returned an invalid name."
        )
    if phone is not None and not isinstance(phone, str):
        raise IdentityUnavailable(
            "Identity & Access Service returned an invalid phone."
        )

    return {
        "account_id": account_id,
        "role": role,
        "full_name": full_name.strip(),
        "phone": phone.strip() if isinstance(phone, str) else None,
        "email": data.get("email"),
    }
