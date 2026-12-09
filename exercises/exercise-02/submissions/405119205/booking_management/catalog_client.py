import requests
from flask import current_app


class CatalogError(Exception):
    """Base class for Service Catalog communication errors."""


class ServiceNotFound(CatalogError):
    pass


class CatalogUnavailable(CatalogError):
    pass


def fetch_service(service_id):
    """Fetch one service from Service Catalog over HTTP."""
    base_url = current_app.config["SERVICE_CATALOG_URL"].rstrip("/")
    url = f"{base_url}/services/{service_id}"

    try:
        response = requests.get(url, timeout=3)
    except requests.RequestException as exc:
        raise CatalogUnavailable("Service Catalog could not be reached.") from exc

    if response.status_code == 404:
        raise ServiceNotFound("Service does not exist.")
    if response.status_code != 200:
        raise CatalogUnavailable(
            "Service Catalog returned an unexpected response."
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise CatalogUnavailable("Service Catalog returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise CatalogUnavailable("Service Catalog returned invalid data.")

    required_fields = ("id", "name", "base_price", "is_available")
    if any(field not in data for field in required_fields):
        raise CatalogUnavailable("Service Catalog returned incomplete data.")

    if not isinstance(data["id"], int) or data["id"] != service_id:
        raise CatalogUnavailable("Service Catalog returned mismatched data.")
    if not isinstance(data["name"], str) or not data["name"].strip():
        raise CatalogUnavailable("Service Catalog returned invalid service name.")
    if not isinstance(data["base_price"], int) or data["base_price"] <= 0:
        raise CatalogUnavailable("Service Catalog returned invalid price.")
    if not isinstance(data["is_available"], bool):
        raise CatalogUnavailable("Service Catalog returned invalid availability.")

    return data
