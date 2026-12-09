from functools import wraps

from flask import g, request

from .database import db
from .errors import ApiError
from .models import Account
from .security import TokenError, decode_access_token


def _extract_bearer_token():
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise ApiError(
            401, "TOKEN_MISSING", "A Bearer access token is required."
        )
    return token.strip()


def jwt_required(view):
    """Validate the JWT and attach the current account to flask.g."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        token = _extract_bearer_token()
        try:
            claims = decode_access_token(token)
        except TokenError as exc:
            raise ApiError(401, "TOKEN_INVALID", str(exc))

        try:
            account_id = int(claims["sub"])
        except (KeyError, TypeError, ValueError):
            raise ApiError(401, "TOKEN_INVALID", "The access token is invalid.")

        account = db.session.get(Account, account_id)
        if account is None:
            raise ApiError(401, "TOKEN_INVALID", "The access token is invalid.")
        if not account.is_active:
            raise ApiError(401, "ACCOUNT_INACTIVE", "This account is inactive.")
        if claims.get("ver") != account.token_version:
            raise ApiError(
                401,
                "TOKEN_REVOKED",
                "The access token is no longer valid. Please log in again.",
            )

        g.current_account = account
        return view(*args, **kwargs)

    return wrapped
