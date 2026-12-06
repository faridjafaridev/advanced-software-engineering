"""HTTP client for the User Service.

The Course Service authenticates callers WITHOUT inspecting the JWT.
It forwards the same Bearer token to the User Service and asks it to
verify the token over HTTP. This module never reads ``users.db``, never
reads the JWT secret, and never imports User Service code.
"""

import os

import httpx

USER_SERVICE_URL_ENV_VAR = "USER_SERVICE_URL"
DEFAULT_USER_SERVICE_URL = "http://127.0.0.1:8001"
USER_SERVICE_TIMEOUT_SECONDS = 3.0


class InvalidToken(Exception):
    """User Service rejected the token (HTTP 401)."""


class UserServiceUnavailable(Exception):
    """User Service is unreachable, timed out, or returned an error."""


def get_user_service_url() -> str:
    return os.environ.get(USER_SERVICE_URL_ENV_VAR, DEFAULT_USER_SERVICE_URL)


def verify_token(token: str) -> int:
    """Ask the User Service to validate ``token``; return the user_id.

    Raises InvalidToken on HTTP 401, UserServiceUnavailable on
    connection errors, timeouts, non-200 responses, or bad payloads.
    """
    url = f"{get_user_service_url().rstrip('/')}/auth/verify"
    try:
        response = httpx.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=USER_SERVICE_TIMEOUT_SECONDS,
        )
    except httpx.HTTPError as exc:  # includes ConnectError, TimeoutException
        raise UserServiceUnavailable(f"User Service request failed: {exc}") from exc

    if response.status_code == 401:
        raise InvalidToken("User Service rejected the token")
    if response.status_code != 200:
        raise UserServiceUnavailable(
            f"User Service returned HTTP {response.status_code}"
        )

    try:
        user_id = int(response.json()["user_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise UserServiceUnavailable(
            f"User Service returned an unexpected payload: {exc}"
        ) from exc
    return user_id
