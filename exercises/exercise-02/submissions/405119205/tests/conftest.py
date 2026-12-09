import pytest

from booking_management.app import create_app as create_booking_app
from booking_management.database import db as booking_db
from identity_service.app import create_app as create_identity_app
from identity_service.database import db as identity_db
from service_catalog.app import create_app as create_catalog_app
from service_catalog.database import db as catalog_db

CUSTOMER_TOKEN = "customer-token"
OTHER_CUSTOMER_TOKEN = "other-customer-token"
ADMIN_TOKEN = "admin-token"
PROVIDER_TOKEN = "provider-token"

IDENTITY_ACCOUNTS = {
    CUSTOMER_TOKEN: {
        "account_id": 1,
        "role": "CUSTOMER",
        "full_name": "John Smith",
        "email": "john@example.com",
        "phone": "09120000000",
    },
    OTHER_CUSTOMER_TOKEN: {
        "account_id": 2,
        "role": "CUSTOMER",
        "full_name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "09120000002",
    },
    ADMIN_TOKEN: {
        "account_id": 3,
        "role": "ADMIN",
        "full_name": "System Administrator",
        "email": "admin@example.com",
        "phone": None,
    },
    PROVIDER_TOKEN: {
        "account_id": 4,
        "role": "PROVIDER",
        "full_name": "Service Provider",
        "email": "provider@example.com",
        "phone": "09120000001",
    },
}


@pytest.fixture(autouse=True)
def default_identity_verification(monkeypatch):
    """Route tests use fake verified accounts unless a test overrides this."""

    def fake_verify(token):
        account = IDENTITY_ACCOUNTS.get(token)
        if account is None:
            from booking_management.identity_client import IdentityUnauthorized

            raise IdentityUnauthorized("invalid token")
        return dict(account)

    monkeypatch.setattr(
        "booking_management.auth.verify_token", fake_verify
    )


@pytest.fixture
def catalog_app(tmp_path):
    app = create_catalog_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'services.db').as_posix()}",
        }
    )
    yield app
    with app.app_context():
        catalog_db.session.remove()
        catalog_db.drop_all()


@pytest.fixture
def catalog_client(catalog_app):
    return catalog_app.test_client()


@pytest.fixture
def booking_app(tmp_path):
    app = create_booking_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'bookings.db').as_posix()}",
            "SERVICE_CATALOG_URL": "http://catalog.test",
            "IDENTITY_SERVICE_URL": "http://identity.test",
        }
    )
    yield app
    with app.app_context():
        booking_db.session.remove()
        booking_db.drop_all()


@pytest.fixture
def booking_client(booking_app):
    return booking_app.test_client()


@pytest.fixture
def identity_app(tmp_path):
    app = create_identity_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'identity.db').as_posix()}",
            "JWT_SECRET_KEY": "test-jwt-secret-key-long-enough-for-hs256",
            "ADMIN_REGISTRATION_KEY": "test-admin-registration-key",
            "PROVIDER_REGISTRATION_KEY": "test-provider-registration-key",
            "APP_ENV": "development",
            "SMTP_HOST": "",
            "SMTP_PORT": "",
            "SMTP_FROM": "",
        }
    )
    yield app
    with app.app_context():
        identity_db.session.remove()
        identity_db.drop_all()


@pytest.fixture
def identity_client(identity_app):
    return identity_app.test_client()
