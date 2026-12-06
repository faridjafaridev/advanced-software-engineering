"""Password hashing and JWT handling.

The JWT signing secret exists ONLY inside the User Service. The Course
Service never sees it; it verifies tokens by calling ``GET /auth/verify``
over HTTP.
"""

import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

JWT_SECRET_ENV_VAR = "JWT_SECRET_KEY"
# Development-only fallback. NEVER use this value in production;
# set the JWT_SECRET_KEY environment variable instead.
DEFAULT_DEV_SECRET_KEY = "dev-only-insecure-secret-change-me"
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120


def get_secret_key() -> str:
    """Return the JWT signing secret (env var, else development fallback)."""
    return os.environ.get(JWT_SECRET_ENV_VAR, DEFAULT_DEV_SECRET_KEY)


def hash_password(password: str) -> str:
    """Hash a plaintext password with bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Check a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), password_hash.encode("utf-8")
    )


def create_access_token(user_id: int) -> str:
    """Create a signed JWT: sub = user ID as string, exp = expiration."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, get_secret_key(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Validate signature + expiration. Raises jwt.PyJWTError on failure."""
    return jwt.decode(token, get_secret_key(), algorithms=[JWT_ALGORITHM])
