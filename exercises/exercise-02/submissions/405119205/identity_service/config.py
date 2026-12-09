import os


def _env_bool(name, default=False):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def apply_environment_config(app):
    """Load Identity & Access settings from environment variables."""
    app.config.update(
        {
            "APP_ENV": os.getenv("APP_ENV", "development"),
            "JWT_SECRET_KEY": os.getenv("JWT_SECRET_KEY", ""),
            "ADMIN_REGISTRATION_KEY": os.getenv("ADMIN_REGISTRATION_KEY", ""),
            "PROVIDER_REGISTRATION_KEY": os.getenv(
                "PROVIDER_REGISTRATION_KEY", ""
            ),
            "SMTP_HOST": os.getenv("SMTP_HOST", ""),
            "SMTP_PORT": os.getenv("SMTP_PORT", ""),
            "SMTP_USERNAME": os.getenv("SMTP_USERNAME", ""),
            "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD", ""),
            "SMTP_FROM": os.getenv("SMTP_FROM", ""),
            "SMTP_USE_TLS": _env_bool("SMTP_USE_TLS", False),
        }
    )
