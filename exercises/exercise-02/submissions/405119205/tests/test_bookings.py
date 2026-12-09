import requests

from booking_management.database import db
from booking_management.identity_client import (
    IdentityUnauthorized,
    IdentityUnavailable,
    verify_token,
)
from booking_management.models import Booking

CUSTOMER_TOKEN = "customer-token"
OTHER_CUSTOMER_TOKEN = "other-customer-token"
ADMIN_TOKEN = "admin-token"
PROVIDER_TOKEN = "provider-token"

CUSTOMER_HEADERS = {"Authorization": f"Bearer {CUSTOMER_TOKEN}"}
OTHER_CUSTOMER_HEADERS = {"Authorization": f"Bearer {OTHER_CUSTOMER_TOKEN}"}
ADMIN_HEADERS = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
PROVIDER_HEADERS = {"Authorization": f"Bearer {PROVIDER_TOKEN}"}
FUTURE_DATE = "2099-01-15T10:00:00+03:30"

DEFAULT_SERVICE = {
    "id": 1,
    "name": "Air Conditioner Repair",
    "category": "HVAC",
    "description": "Inspection, cleaning, and repair of air conditioning units.",
    "base_price": 450000,
    "estimated_duration": 90,
    "is_available": True,
}


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self.payload = payload if payload is not None else {}

    def json(self):
        return self.payload


def mock_catalog(monkeypatch, payload=None, status_code=200, exc=None):
    calls = []
    service = dict(DEFAULT_SERVICE)
    if payload:
        service.update(payload)

    def fake_get(url, timeout=None):
        calls.append({"url": url, "timeout": timeout})
        if exc is not None:
            raise exc
        return FakeResponse(status_code, service)

    monkeypatch.setattr(
        "booking_management.catalog_client.requests.get", fake_get
    )
    return calls


def mock_identity_unavailable(monkeypatch):
    def fake_verify(token):
        raise IdentityUnavailable("identity down")

    monkeypatch.setattr("booking_management.auth.verify_token", fake_verify)


def booking_payload(**overrides):
    payload = {
        "service_id": 1,
        "address": "Example Street",
        "problem_description": "Air conditioner is not cooling.",
        "preferred_date": FUTURE_DATE,
    }
    payload.update(overrides)
    return payload


def create_booking(client, headers=None, **overrides):
    return client.post(
        "/repair-requests",
        json=booking_payload(**overrides),
        headers=headers or CUSTOMER_HEADERS,
    )


def get_booking_id(app, booking_code):
    with app.app_context():
        booking = db.session.scalar(
            db.select(Booking).where(Booking.booking_code == booking_code)
        )
        assert booking is not None
        return booking.id


def get_booking_row(app, booking_code):
    with app.app_context():
        booking = db.session.scalar(
            db.select(Booking).where(Booking.booking_code == booking_code)
        )
        assert booking is not None
        return {
            "id": booking.id,
            "customer_id": booking.customer_id,
            "customer_name": booking.customer_name,
            "phone": booking.phone,
            "status": booking.status,
            "payment_status": booking.payment_status,
            "paid_amount": booking.paid_amount,
            "paid_at": booking.paid_at,
            "refund_amount": booking.refund_amount,
            "refunded_at": booking.refunded_at,
            "completed_at": booking.completed_at,
            "cancelled_at": booking.cancelled_at,
            "cancellation_reason": booking.cancellation_reason,
        }


def count_bookings(app):
    with app.app_context():
        return len(db.session.scalars(db.select(Booking)).all())


def confirm_booking(app, client, booking_code):
    booking_id = get_booking_id(app, booking_code)
    return client.patch(
        f"/admin/repair-requests/{booking_id}/status",
        json={"status": "CONFIRMED"},
        headers=ADMIN_HEADERS,
    )


def pay_booking(client, booking_code, headers=None):
    return client.post(
        f"/repair-requests/{booking_code}/pay", headers=headers or CUSTOMER_HEADERS
    )


def complete_booking(client, booking_code, headers=None):
    return client.post(
        f"/repair-requests/{booking_code}/complete",
        headers=headers or CUSTOMER_HEADERS,
    )


def cancel_booking(client, booking_code, headers=None, **kwargs):
    return client.post(
        f"/repair-requests/{booking_code}/cancel",
        headers=headers or CUSTOMER_HEADERS,
        **kwargs,
    )


def create_paid_booking(app, client, monkeypatch):
    mock_catalog(monkeypatch)
    response = create_booking(client)
    assert response.status_code == 201
    code = response.get_json()["booking_code"]
    assert confirm_booking(app, client, code).status_code == 200
    assert pay_booking(client, code).status_code == 200
    return code


# ---------------------------------------------------------------------------
# Booking creation and Service Catalog integration
# ---------------------------------------------------------------------------


def test_create_booking_with_valid_service(monkeypatch, booking_client):
    calls = mock_catalog(monkeypatch)

    response = create_booking(booking_client)

    assert response.status_code == 201
    data = response.get_json()
    assert data["status"] == "PENDING"
    assert data["payment_status"] == "UNPAID"
    assert data["service_name"] == "Air Conditioner Repair"
    assert data["estimated_price"] == 450000
    assert len(data["booking_code"]) >= 20
    assert calls[0]["timeout"] == 3
    assert calls[0]["url"] == "http://catalog.test/services/1"


def test_create_booking_uses_verified_identity_profile(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)

    response = create_booking(
        booking_client,
        customer_name="Attacker",
        phone="00000000000",
    )

    assert response.status_code == 201
    code = response.get_json()["booking_code"]
    row = get_booking_row(booking_app, code)
    assert row["customer_id"] == 1
    assert row["customer_name"] == "John Smith"
    assert row["phone"] == "09120000000"


def test_create_booking_for_nonexistent_service(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch, status_code=404, payload={})

    response = create_booking(booking_client)

    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "SERVICE_NOT_FOUND"
    assert count_bookings(booking_app) == 0


def test_create_booking_for_unavailable_service(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch, payload={"is_available": False})

    response = create_booking(booking_client)

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert count_bookings(booking_app) == 0


def test_catalog_connection_failure(monkeypatch, booking_app, booking_client):
    mock_catalog(monkeypatch, exc=requests.ConnectionError("catalog down"))

    response = create_booking(booking_client)

    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "CATALOG_UNAVAILABLE"
    assert count_bookings(booking_app) == 0


def test_booking_health(booking_client):
    response = booking_client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "service": "booking-management",
    }


# ---------------------------------------------------------------------------
# Identity integration and authorization
# ---------------------------------------------------------------------------


def test_identity_client_forwards_header_and_timeout(
    monkeypatch, booking_app
):
    calls = []

    def fake_get(url, headers=None, timeout=None):
        calls.append({"url": url, "headers": headers, "timeout": timeout})
        return FakeResponse(
            200,
            {
                "account_id": 7,
                "role": "CUSTOMER",
                "full_name": "Test User",
                "email": "test@example.com",
                "phone": "09120000000",
            },
        )

    monkeypatch.setattr(
        "booking_management.identity_client.requests.get", fake_get
    )

    with booking_app.app_context():
        account = verify_token("sample-token")

    assert account["account_id"] == 7
    assert calls[0]["url"] == "http://identity.test/auth/verify"
    assert calls[0]["headers"] == {"Authorization": "Bearer sample-token"}
    assert calls[0]["timeout"] == 3


def test_identity_client_rejects_401(monkeypatch, booking_app):
    monkeypatch.setattr(
        "booking_management.identity_client.requests.get",
        lambda *args, **kwargs: FakeResponse(401, {}),
    )

    with booking_app.app_context():
        try:
            verify_token("bad-token")
        except IdentityUnauthorized:
            pass
        else:
            raise AssertionError("IdentityUnauthorized was not raised")


def test_identity_client_maps_connection_error(monkeypatch, booking_app):
    def fake_get(*args, **kwargs):
        raise requests.ConnectionError("identity down")

    monkeypatch.setattr(
        "booking_management.identity_client.requests.get", fake_get
    )

    with booking_app.app_context():
        try:
            verify_token("any-token")
        except IdentityUnavailable:
            pass
        else:
            raise AssertionError("IdentityUnavailable was not raised")


def test_missing_jwt_returns_401(booking_client):
    response = booking_client.get(
        "/repair-requests/does-not-matter", headers={}
    )

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "TOKEN_MISSING"


def test_invalid_jwt_returns_401(booking_client):
    response = booking_client.get(
        "/repair-requests/does-not-matter",
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "IDENTITY_UNAUTHORIZED"


def test_identity_unavailable_returns_503(
    monkeypatch, booking_client
):
    mock_identity_unavailable(monkeypatch)

    response = create_booking(booking_client)

    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "IDENTITY_UNAVAILABLE"


def test_customer_cannot_use_admin_endpoints(booking_client):
    response = booking_client.get("/admin/repair-requests", headers=CUSTOMER_HEADERS)

    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "FORBIDDEN"


def test_customer_cannot_use_provider_endpoints(booking_client):
    response = booking_client.get(
        "/provider/repair-requests", headers=CUSTOMER_HEADERS
    )

    assert response.status_code == 403


def test_admin_cannot_use_provider_endpoints(booking_client):
    response = booking_client.get(
        "/provider/repair-requests", headers=ADMIN_HEADERS
    )

    assert response.status_code == 403


def test_provider_cannot_use_admin_endpoints(booking_client):
    response = booking_client.get("/admin/repair-requests", headers=PROVIDER_HEADERS)

    assert response.status_code == 403


def test_admin_cannot_create_booking(booking_client):
    response = booking_client.post(
        "/repair-requests", json=booking_payload(), headers=ADMIN_HEADERS
    )

    assert response.status_code == 403


# ---------------------------------------------------------------------------
# Tracking and ownership isolation
# ---------------------------------------------------------------------------


def test_track_booking(monkeypatch, booking_client):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = booking_client.get(
        f"/repair-requests/{code}", headers=CUSTOMER_HEADERS
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["booking_code"] == code
    assert data["status"] == "PENDING"
    assert data["payment_status"] == "UNPAID"


def test_track_booking_with_invalid_code(booking_client):
    response = booking_client.get(
        "/repair-requests/not-a-real-code", headers=CUSTOMER_HEADERS
    )

    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "BOOKING_NOT_FOUND"


def test_customer_cannot_view_another_customers_booking(
    monkeypatch, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = booking_client.get(
        f"/repair-requests/{code}", headers=OTHER_CUSTOMER_HEADERS
    )

    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "BOOKING_FORBIDDEN"


def test_customer_cannot_pay_another_customers_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)

    response = pay_booking(booking_client, code, headers=OTHER_CUSTOMER_HEADERS)

    assert response.status_code == 403
    assert get_booking_row(booking_app, code)["payment_status"] == "UNPAID"


def test_customer_cannot_complete_another_customers_booking(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)

    response = complete_booking(
        booking_client, code, headers=OTHER_CUSTOMER_HEADERS
    )

    assert response.status_code == 403
    assert get_booking_row(booking_app, code)["status"] == "CONFIRMED"


def test_customer_cannot_cancel_another_customers_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = cancel_booking(
        booking_client, code, headers=OTHER_CUSTOMER_HEADERS
    )

    assert response.status_code == 403
    assert get_booking_row(booking_app, code)["status"] == "PENDING"


# ---------------------------------------------------------------------------
# Admin lifecycle
# ---------------------------------------------------------------------------


def test_admin_confirms_pending_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = confirm_booking(booking_app, booking_client, code)

    assert response.status_code == 200
    assert response.get_json()["status"] == "CONFIRMED"
    assert get_booking_row(booking_app, code)["payment_status"] == "UNPAID"


def test_admin_cannot_mark_booking_completed(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.patch(
        f"/admin/repair-requests/{booking_id}/status",
        json={"status": "COMPLETED"},
        headers=ADMIN_HEADERS,
    )

    assert response.status_code == 409
    assert get_booking_row(booking_app, code)["status"] == "PENDING"


def test_admin_cannot_mark_booking_paid(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.patch(
        f"/admin/repair-requests/{booking_id}/status",
        json={"status": "PAID"},
        headers=ADMIN_HEADERS,
    )

    assert response.status_code == 422


def test_admin_cannot_confirm_non_pending_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    assert confirm_booking(booking_app, booking_client, code).status_code == 200

    response = confirm_booking(booking_app, booking_client, code)

    assert response.status_code == 409


# ---------------------------------------------------------------------------
# Payment and completion
# ---------------------------------------------------------------------------


def test_customer_cannot_pay_before_confirmation(
    monkeypatch, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = pay_booking(booking_client, code)

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "PAYMENT_NOT_ALLOWED"


def test_customer_pays_confirmed_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)

    response = pay_booking(booking_client, code)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CONFIRMED"
    assert data["payment_status"] == "PAID"
    assert data["paid_amount"] == 450000
    assert data["simulated"] is True
    row = get_booking_row(booking_app, code)
    assert row["paid_amount"] == 450000
    assert row["paid_at"] is not None


def test_repeated_payment_returns_conflict(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)
    assert pay_booking(booking_client, code).status_code == 200

    response = pay_booking(booking_client, code)

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "ALREADY_PAID"


def test_customer_completes_confirmed_paid_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)
    pay_booking(booking_client, code)

    response = complete_booking(booking_client, code)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "COMPLETED"
    assert data["payment_status"] == "PAID"
    assert data["completed_at"] is not None
    assert get_booking_row(booking_app, code)["completed_at"] is not None


def test_customer_cannot_complete_unpaid_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)

    response = complete_booking(booking_client, code)

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "PAYMENT_REQUIRED"


def test_customer_cannot_cancel_completed_booking(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    assert complete_booking(booking_client, code).status_code == 200

    response = cancel_booking(booking_client, code)

    assert response.status_code == 409


# ---------------------------------------------------------------------------
# Customer cancellation and refunds
# ---------------------------------------------------------------------------


def test_customer_cancels_pending_unpaid_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    response = cancel_booking(
        booking_client, code, json={"reason": "Changed my mind"}
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CANCELLED_BY_CUSTOMER"
    assert data["payment_status"] == "UNPAID"
    assert data["refund_amount"] is None
    assert data["simulated_refund"] is False
    row = get_booking_row(booking_app, code)
    assert row["cancellation_reason"] == "Changed my mind"
    assert row["cancelled_at"] is not None


def test_customer_cancels_confirmed_unpaid_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)

    response = cancel_booking(booking_client, code)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CANCELLED_BY_CUSTOMER"
    assert data["payment_status"] == "UNPAID"
    assert data["cancellation_reason"] == "Cancelled by customer"


def test_customer_cancels_paid_booking_and_gets_full_refund(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)

    response = cancel_booking(booking_client, code)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CANCELLED_BY_CUSTOMER"
    assert data["payment_status"] == "REFUNDED"
    assert data["refund_amount"] == 450000
    assert data["simulated_refund"] is True
    row = get_booking_row(booking_app, code)
    assert row["refund_amount"] == row["paid_amount"]
    assert row["refunded_at"] is not None


def test_repeated_refund_returns_conflict(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    assert cancel_booking(booking_client, code).status_code == 200

    response = cancel_booking(booking_client, code)

    assert response.status_code == 409


def test_paid_at_and_refunded_at_are_stored(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    paid_row = get_booking_row(booking_app, code)
    assert paid_row["paid_at"] is not None

    assert cancel_booking(booking_client, code).status_code == 200

    refunded_row = get_booking_row(booking_app, code)
    assert refunded_row["refunded_at"] is not None
    assert refunded_row["refunded_at"] >= paid_row["paid_at"]


# ---------------------------------------------------------------------------
# Provider operations
# ---------------------------------------------------------------------------


def test_provider_lists_confirmed_and_paid_bookings(
    monkeypatch, booking_app, booking_client
):
    create_paid_booking(booking_app, booking_client, monkeypatch)

    response = booking_client.get(
        "/provider/repair-requests", headers=PROVIDER_HEADERS
    )

    assert response.status_code == 200
    data = response.get_json()
    assert len(data["bookings"]) == 1
    assert "booking_code" not in data["bookings"][0]
    assert data["bookings"][0]["status"] == "CONFIRMED"
    assert data["bookings"][0]["payment_status"] == "PAID"


def test_provider_filters(monkeypatch, booking_app, booking_client):
    create_paid_booking(booking_app, booking_client, monkeypatch)

    matching_service = booking_client.get(
        "/provider/repair-requests?service_id=1", headers=PROVIDER_HEADERS
    )
    other_service = booking_client.get(
        "/provider/repair-requests?service_id=2", headers=PROVIDER_HEADERS
    )
    matching_date = booking_client.get(
        "/provider/repair-requests?preferred_date=2099-01-15", headers=PROVIDER_HEADERS
    )
    other_date = booking_client.get(
        "/provider/repair-requests?preferred_date=2099-01-16", headers=PROVIDER_HEADERS
    )

    assert len(matching_service.get_json()["bookings"]) == 1
    assert len(other_service.get_json()["bookings"]) == 0
    assert len(matching_date.get_json()["bookings"]) == 1
    assert len(other_date.get_json()["bookings"]) == 0


def test_provider_cancels_paid_booking_with_full_refund(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.post(
        f"/provider/repair-requests/{booking_id}/cancel",
        json={"reason": "Technician unavailable"},
        headers=PROVIDER_HEADERS,
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "CANCELLED_BY_PROVIDER"
    assert data["payment_status"] == "REFUNDED"
    assert data["refund_amount"] == 450000
    assert data["simulated_refund"] is True
    row = get_booking_row(booking_app, code)
    assert row["cancellation_reason"] == "Technician unavailable"
    assert row["refund_amount"] == row["paid_amount"]


def test_provider_cannot_cancel_unpaid_booking(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]
    confirm_booking(booking_app, booking_client, code)
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.post(
        f"/provider/repair-requests/{booking_id}/cancel",
        json={"reason": "Not paid"},
        headers=PROVIDER_HEADERS,
    )

    assert response.status_code == 409


def test_provider_cannot_cancel_completed_booking(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    assert complete_booking(booking_client, code).status_code == 200
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.post(
        f"/provider/repair-requests/{booking_id}/cancel",
        json={"reason": "Too late"},
        headers=PROVIDER_HEADERS,
    )

    assert response.status_code == 409


def test_provider_cancel_requires_reason(
    monkeypatch, booking_app, booking_client
):
    code = create_paid_booking(booking_app, booking_client, monkeypatch)
    booking_id = get_booking_id(booking_app, code)

    response = booking_client.post(
        f"/provider/repair-requests/{booking_id}/cancel",
        json={},
        headers=PROVIDER_HEADERS,
    )

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Admin listing
# ---------------------------------------------------------------------------


def test_admin_list_hides_booking_code(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    create_booking(booking_client)

    response = booking_client.get("/admin/repair-requests", headers=ADMIN_HEADERS)

    assert response.status_code == 200
    assert "booking_code" not in response.get_data(as_text=True)


def test_admin_list_filters_by_status(
    monkeypatch, booking_app, booking_client
):
    mock_catalog(monkeypatch)
    first = create_booking(booking_client).get_json()["booking_code"]
    create_booking(booking_client)
    confirm_booking(booking_app, booking_client, first)

    pending = booking_client.get(
        "/admin/repair-requests?status=PENDING", headers=ADMIN_HEADERS
    )
    confirmed = booking_client.get(
        "/admin/repair-requests?status=CONFIRMED", headers=ADMIN_HEADERS
    )

    assert len(pending.get_json()["bookings"]) == 1
    assert len(confirmed.get_json()["bookings"]) == 1


# ---------------------------------------------------------------------------
# Snapshots and validation
# ---------------------------------------------------------------------------


def test_snapshot_does_not_change_when_catalog_changes(
    monkeypatch, booking_client
):
    mock_catalog(monkeypatch)
    code = create_booking(booking_client).get_json()["booking_code"]

    mock_catalog(
        monkeypatch,
        payload={"name": "Changed Service", "base_price": 999999},
    )
    response = booking_client.get(
        f"/repair-requests/{code}", headers=CUSTOMER_HEADERS
    )

    data = response.get_json()
    assert data["service_name"] == "Air Conditioner Repair"
    assert data["estimated_price"] == 450000


def test_preferred_date_in_the_past_is_rejected(
    monkeypatch, booking_client
):
    mock_catalog(monkeypatch)

    response = create_booking(
        booking_client, preferred_date="2000-01-01T10:00:00+03:30"
    )

    assert response.status_code == 422


def test_preferred_date_without_timezone_is_rejected(
    monkeypatch, booking_client
):
    mock_catalog(monkeypatch)

    response = create_booking(
        booking_client, preferred_date="2099-01-15T10:00:00"
    )

    assert response.status_code == 422


def test_openapi_marks_all_protected_booking_routes_with_bearer_auth(booking_client):
    response = booking_client.get("/openapi.json")
    assert response.status_code == 200
    spec = response.get_json()

    expected_operations = {
        ("/repair-requests", "post"),
        ("/repair-requests/{booking_code}", "get"),
        ("/repair-requests/{booking_code}/pay", "post"),
        ("/repair-requests/{booking_code}/complete", "post"),
        ("/repair-requests/{booking_code}/cancel", "post"),
        ("/admin/repair-requests", "get"),
        ("/admin/repair-requests/{booking_id}/status", "patch"),
        ("/provider/repair-requests", "get"),
        ("/provider/repair-requests/{booking_id}/cancel", "post"),
    }

    assert "BearerAuth" in spec["components"]["securitySchemes"]
    for path, method in expected_operations:
        operation = spec["paths"][path][method]
        assert operation.get("security") == [{"BearerAuth": []}]
