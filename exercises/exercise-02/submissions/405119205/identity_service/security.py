import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

ACCESS_TOKEN_LIFETIME = timedelta(hours=1)
RESET_TOKEN_LIFETIME = timedelta(minutes=30)


class TokenError(Exception):
    """Raised when a JWT cannot be trusted."""


def hash_password(password):
    """Hash a password with a salted, slow algorithm (Werkzeug default)."""
    return generate_password_hash(password)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


def create_access_token(account):
    """Create a signed HS256 access token for an account."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(account.id),
        "role": account.role,
        "ver": account.token_version,
        "iat": now,
        "exp": now + ACCESS_TOKEN_LIFETIME,
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )


def decode_access_token(token):
    """Verify signature and expiration, then return the claims."""
    try:
        return jwt.decode(
            token,
            current_app.config["JWT_SECRET_KEY"],
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError as exc:
        raise TokenError("The access token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise TokenError("The access token is invalid.") from exc


def generate_reset_token():
    """Return a cryptographically secure raw reset token."""
    return secrets.token_urlsafe(32)


def hash_reset_token(raw_token):
    """Return the SHA-256 hex digest stored for a reset token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
