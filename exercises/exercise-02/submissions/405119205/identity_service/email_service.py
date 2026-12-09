import smtplib
from email.message import EmailMessage

from flask import current_app


class EmailNotConfigured(Exception):
    """Raised when no delivery channel is allowed in this environment."""


def is_smtp_configured():
    config = current_app.config
    return bool(
        config.get("SMTP_HOST")
        and config.get("SMTP_PORT")
        and config.get("SMTP_FROM")
    )


def _send_via_smtp(account, raw_token):
    config = current_app.config
    message = EmailMessage()
    message["Subject"] = "HomeFix password reset"
    message["From"] = config["SMTP_FROM"]
    message["To"] = account.email
    message.set_content(
        "We received a request to reset your HomeFix password.\n\n"
        f"Reset token: {raw_token}\n\n"
        "This token expires in 30 minutes and can be used only once.\n"
        "If you did not request a password reset, you can ignore this email."
    )

    with smtplib.SMTP(
        config["SMTP_HOST"], int(config["SMTP_PORT"]), timeout=10
    ) as server:
        if config.get("SMTP_USE_TLS"):
            server.starttls()
        if config.get("SMTP_USERNAME"):
            server.login(
                config["SMTP_USERNAME"], config.get("SMTP_PASSWORD") or ""
            )
        server.send_message(message)


def send_password_reset_email(account, raw_token):
    """Deliver a reset token by SMTP, or print it in development only."""
    if is_smtp_configured():
        _send_via_smtp(account, raw_token)
        return "smtp"

    if current_app.config.get("APP_ENV") == "development":
        # Development-only console delivery. Never do this in production.
        print(
            "[HomeFix development email]\n"
            f"To: {account.email}\n"
            f"Password reset token: {raw_token}\n"
            "This token expires in 30 minutes.\n",
            flush=True,
        )
        return "console"

    raise EmailNotConfigured("SMTP is not configured.")
