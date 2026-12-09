from functools import wraps

from flask import g, request

from .errors import ApiError
from .identity_client import (
    IdentityUnauthorized,
    IdentityUnavailable,
    verify_token,
)


def _bearer_token():
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise ApiError(
            401, "TOKEN_MISSING", "A Bearer access token is required."
        )
    return token.strip()


def _authenticate():
    token = _bearer_token()
    try:
        return verify_token(token)
    except IdentityUnauthorized:
        raise ApiError(
            401,
            "IDENTITY_UNAUTHORIZED",
            "The access token is missing, invalid, or expired.",
        )
    except IdentityUnavailable:
        raise ApiError(
            503,
            "IDENTITY_UNAVAILABLE",
            "Identity & Access Service is unavailable. Please try again later.",
        )


def roles_required(*roles):
    """Allow the view only for the given roles, verified by Identity."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            account = _authenticate()
            if account["role"] not in roles:
                raise ApiError(
                    403,
                    "FORBIDDEN",
                    "You do not have permission to perform this action.",
                )
            g.current_account = account
            return view(*args, **kwargs)

        return wrapped

    return decorator


customer_required = roles_required("CUSTOMER")
admin_required = roles_required("ADMIN")
provider_required = roles_required("PROVIDER")
