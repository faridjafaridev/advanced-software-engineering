import hmac
from datetime import timedelta

from flask import current_app, g, request
from flask_smorest import Blueprint
from sqlalchemy import update

from . import email_service
from .auth import jwt_required
from .database import db
from .errors import ApiError
from .models import Account, PasswordResetToken, utc_now_naive
from .schemas import (
    AccountSchema,
    CustomerRegistrationSchema,
    ForgotPasswordSchema,
    HealthSchema,
    LoginResultSchema,
    LoginSchema,
    MessageSchema,
    ResetPasswordSchema,
    StaffRegistrationSchema,
    VerifyResultSchema,
)
from .security import (
    RESET_TOKEN_LIFETIME,
    create_access_token,
    generate_reset_token,
    hash_password,
    hash_reset_token,
    verify_password,
)

bp = Blueprint(
    "identity", __name__, description="HomeFix identity and access"
)

GENERIC_RESET_MESSAGE = (
    "If an account exists for this email, "
    "password reset instructions have been sent."
)


def _normalize_email(value):
    return value.strip().lower()


def _find_account_by_email(email):
    return db.session.scalar(
        db.select(Account).where(Account.email == _normalize_email(email))
    )


def _create_account(data, role):
    email = _normalize_email(data["email"])

    if db.session.scalar(
        db.select(Account.id).where(Account.email == email)
    ) is not None:
        raise ApiError(
            409,
            "EMAIL_ALREADY_REGISTERED",
            "An account with this email already exists.",
        )

    phone = (data.get("phone") or "").strip() or None
    if role == "CUSTOMER" and phone is None:
        raise ApiError(
            422, "VALIDATION_ERROR", "Phone is required for customers."
        )

    account = Account(
        full_name=data["full_name"].strip(),
        email=email,
        phone=phone,
        password_hash=hash_password(data["password"]),
        role=role,
        is_active=True,
        token_version=0,
    )
    db.session.add(account)
    db.session.commit()
    return account


def _check_registration_key(header_name, config_name, error_code, role):
    expected = current_app.config.get(config_name) or ""
    provided = request.headers.get(header_name) or ""

    if (
        not expected
        or not provided
        or not hmac.compare_digest(
            provided.encode("utf-8"), expected.encode("utf-8")
        )
    ):
        raise ApiError(
            401,
            error_code,
            f"{role} registration key is missing or invalid.",
        )


@bp.route("/health", methods=["GET"])
@bp.response(200, HealthSchema)
def health():
    return {"status": "ok", "service": "identity-access"}


@bp.route("/auth/register", methods=["POST"])
@bp.arguments(CustomerRegistrationSchema)
@bp.response(201, AccountSchema)
def register_customer(data):
    return _create_account(data, "CUSTOMER")


@bp.route("/auth/admin/register", methods=["POST"])
@bp.arguments(StaffRegistrationSchema)
@bp.response(201, AccountSchema)
def register_admin(data):
    _check_registration_key(
        "X-Admin-Registration-Key",
        "ADMIN_REGISTRATION_KEY",
        "ADMIN_REGISTRATION_UNAUTHORIZED",
        "Admin",
    )
    return _create_account(data, "ADMIN")


@bp.route("/auth/provider/register", methods=["POST"])
@bp.arguments(StaffRegistrationSchema)
@bp.response(201, AccountSchema)
def register_provider(data):
    _check_registration_key(
        "X-Provider-Registration-Key",
        "PROVIDER_REGISTRATION_KEY",
        "PROVIDER_REGISTRATION_UNAUTHORIZED",
        "Provider",
    )
    return _create_account(data, "PROVIDER")


@bp.route("/auth/login", methods=["POST"])
@bp.arguments(LoginSchema)
@bp.response(200, LoginResultSchema)
def login(data):
    account = _find_account_by_email(data["email"])

    if (
        account is None
        or not verify_password(account.password_hash, data["password"])
    ):
        raise ApiError(
            401, "INVALID_CREDENTIALS", "Invalid email or password."
        )

    if not account.is_active:
        raise ApiError(401, "ACCOUNT_INACTIVE", "This account is inactive.")

    return {
        "access_token": create_access_token(account),
        "token_type": "bearer",
        "role": account.role,
    }


@bp.route("/auth/forgot-password", methods=["POST"])
@bp.arguments(ForgotPasswordSchema)
@bp.response(200, MessageSchema)
def forgot_password(data):
    generic_response = {"message": GENERIC_RESET_MESSAGE}

    if (
        not email_service.is_smtp_configured()
        and current_app.config.get("APP_ENV") != "development"
    ):
        raise ApiError(
            503,
            "EMAIL_NOT_CONFIGURED",
            "Password reset email delivery is not configured.",
        )

    account = _find_account_by_email(data["email"])
    if account is None or not account.is_active:
        return generic_response

    now = utc_now_naive()

    # Invalidate every previous unused token for this account.
    db.session.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.account_id == account.id,
            PasswordResetToken.used_at.is_(None),
        )
        .values(used_at=now)
    )

    raw_token = generate_reset_token()
    reset_token = PasswordResetToken(
        account_id=account.id,
        token_hash=hash_reset_token(raw_token),
        expires_at=now + RESET_TOKEN_LIFETIME,
    )
    db.session.add(reset_token)
    db.session.commit()

    try:
        email_service.send_password_reset_email(account, raw_token)
    except Exception:
        # Never log the raw token. The API response stays generic.
        current_app.logger.exception(
            "Could not deliver the password reset email."
        )

    return generic_response


@bp.route("/auth/reset-password", methods=["POST"])
@bp.arguments(ResetPasswordSchema)
@bp.response(200, MessageSchema)
def reset_password(data):
    now = utc_now_naive()
    token_hash = hash_reset_token(data["token"])

    reset_token = db.session.scalar(
        db.select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash
        )
    )

    if (
        reset_token is None
        or reset_token.used_at is not None
        or reset_token.expires_at <= now
    ):
        raise ApiError(
            400,
            "INVALID_RESET_TOKEN",
            "The reset token is invalid, expired, or already used.",
        )

    account = db.session.get(Account, reset_token.account_id)
    if account is None or not account.is_active:
        raise ApiError(
            400,
            "INVALID_RESET_TOKEN",
            "The reset token is invalid, expired, or already used.",
        )

    account.password_hash = hash_password(data["new_password"])
    account.token_version += 1
    account.updated_at = now
    reset_token.used_at = now

    # Invalidate other outstanding tokens; all changes commit together.
    db.session.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.account_id == account.id,
            PasswordResetToken.id != reset_token.id,
            PasswordResetToken.used_at.is_(None),
        )
        .values(used_at=now)
    )
    db.session.commit()

    return {"message": "Password has been reset successfully."}


@bp.route("/auth/verify", methods=["GET"])
@bp.response(200, VerifyResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@jwt_required
def verify():
    account = g.current_account
    return {
        "account_id": account.id,
        "role": account.role,
        "full_name": account.full_name,
        "email": account.email,
        "phone": account.phone,
    }
