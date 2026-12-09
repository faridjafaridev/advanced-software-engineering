from datetime import datetime, timezone

from .database import db

ACCOUNT_ROLES = ("CUSTOMER", "ADMIN", "PROVIDER")


def utc_now_naive():
    """Return the current UTC time as a naive datetime for SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(16), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    token_version = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now_naive,
        onupdate=utc_now_naive,
    )

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('CUSTOMER', 'ADMIN', 'PROVIDER')",
            name="ck_accounts_role",
        ),
        db.CheckConstraint(
            "token_version >= 0", name="ck_accounts_token_version_non_negative"
        ),
    )

    def __repr__(self):
        return f"<Account {self.id} {self.role}>"


class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(
        db.Integer, db.ForeignKey("accounts.id"), nullable=False, index=True
    )
    token_hash = db.Column(
        db.String(64), nullable=False, unique=True, index=True
    )
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)

    def __repr__(self):
        return f"<PasswordResetToken {self.id} account={self.account_id}>"
