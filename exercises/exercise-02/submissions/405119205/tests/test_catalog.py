from service_catalog.app import create_app
from service_catalog.database import db
from service_catalog.models import Service


def test_list_services(catalog_client):
    response = catalog_client.get("/services")

    assert response.status_code == 200
    services = response.get_json()["services"]
    assert len(services) == 5
    assert all(service["is_available"] for service in services)


def test_get_service_details(catalog_client):
    response = catalog_client.get("/services/1")

    assert response.status_code == 200
    service = response.get_json()
    assert service["id"] == 1
    assert service["name"] == "Air Conditioner Repair"
    assert service["base_price"] == 450000


def test_get_invalid_service(catalog_client):
    response = catalog_client.get("/services/9999")

    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "SERVICE_NOT_FOUND"


def test_health(catalog_client):
    response = catalog_client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "service": "service-catalog"}


def test_seeding_is_idempotent_after_restart(tmp_path):
    database_uri = f"sqlite:///{(tmp_path / 'services.db').as_posix()}"

    first_app = create_app(
        {"TESTING": True, "SQLALCHEMY_DATABASE_URI": database_uri}
    )
    with first_app.app_context():
        first_count = len(db.session.scalars(db.select(Service)).all())

    second_app = create_app(
        {"TESTING": True, "SQLALCHEMY_DATABASE_URI": database_uri}
    )
    with second_app.app_context():
        second_count = len(db.session.scalars(db.select(Service)).all())

    assert first_count == 5
    assert second_count == 5
