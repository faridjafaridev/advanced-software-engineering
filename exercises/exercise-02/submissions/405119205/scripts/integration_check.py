"""End-to-end HTTP integration check for the three HomeFix services.

Run this script while Service Catalog, Booking Management, and Identity &
Access are running as independent processes.

Required environment variables for staff-account provisioning:
    ADMIN_REGISTRATION_KEY
    PROVIDER_REGISTRATION_KEY

Optional password-reset check:
    IDENTITY_LOG_FILE - file receiving the Identity service's development
                        console output. This check is skipped when omitted.

The script creates uniquely named test accounts and bookings. It does not
assume fixed service IDs, booking IDs, customer names, or prices.
"""

from __future__ import annotations

import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

CATALOG_URL = os.getenv("SERVICE_CATALOG_URL", "http://127.0.0.1:5001").rstrip("/")
BOOKING_URL = os.getenv("BOOKING_SERVICE_URL", "http://127.0.0.1:5002").rstrip("/")
IDENTITY_URL = os.getenv("IDENTITY_SERVICE_URL", "http://127.0.0.1:5003").rstrip("/")
ADMIN_KEY = os.getenv("ADMIN_REGISTRATION_KEY", "")
PROVIDER_KEY = os.getenv("PROVIDER_REGISTRATION_KEY", "")
IDENTITY_LOG_FILE = os.getenv("IDENTITY_LOG_FILE", "")
TIMEOUT_SECONDS = 5

checks_passed = 0
failures: list[str] = []


class IntegrationAbort(Exception):
    """Raised when a failed prerequisite makes later checks meaningless."""


def check(name: str, condition: bool, detail: str = "") -> bool:
    global checks_passed
    if condition:
        checks_passed += 1
        print(f"PASS  {name}")
        return True
    failures.append(name)
    suffix = f" ({detail})" if detail else ""
    print(f"FAIL  {name}{suffix}")
    return False


def request(
    name: str,
    method: str,
    url: str,
    expected_status: int,
    *,
    required: bool = False,
    **kwargs: Any,
) -> requests.Response | None:
    kwargs.setdefault("timeout", TIMEOUT_SECONDS)
    try:
        response = requests.request(method, url, **kwargs)
    except requests.RequestException as exc:
        check(name, False, f"HTTP request failed: {exc.__class__.__name__}")
        if required:
            raise IntegrationAbort(name) from exc
        return None

    ok = response.status_code == expected_status
    check(
        name,
        ok,
        f"expected HTTP {expected_status}, received {response.status_code}; "
        f"body={response.text[:400]}",
    )
    if required and not ok:
        raise IntegrationAbort(name)
    return response


def response_json(response: requests.Response | None, name: str) -> dict[str, Any]:
    if response is None:
        raise IntegrationAbort(f"{name}: no HTTP response")
    try:
        value = response.json()
    except ValueError as exc:
        check(name, False, "response was not valid JSON")
        raise IntegrationAbort(name) from exc
    if not isinstance(value, dict):
        check(name, False, "expected a JSON object")
        raise IntegrationAbort(name)
    return value


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def require_config() -> None:
    missing = []
    if not ADMIN_KEY:
        missing.append("ADMIN_REGISTRATION_KEY")
    if not PROVIDER_KEY:
        missing.append("PROVIDER_REGISTRATION_KEY")
    if missing:
        message = ", ".join(missing)
        print(f"CONFIG ERROR: set these environment variables before running: {message}")
        raise IntegrationAbort("missing registration configuration")


def login(email: str, password: str, role: str, label: str | None = None) -> str:
    display_name = label or role
    response = request(
        f"{display_name} login",
        "POST",
        f"{IDENTITY_URL}/auth/login",
        200,
        required=True,
        json={"email": email, "password": password},
    )
    data = response_json(response, f"{display_name} login response")
    token = data.get("access_token")
    check(f"{display_name} login returns access token", isinstance(token, str) and bool(token))
    if not isinstance(token, str) or not token:
        raise IntegrationAbort(f"{display_name} login did not return an access token")
    check(f"{display_name} login returns correct role", data.get("role") == role,
          f"role={data.get('role')!r}")
    return token


def create_booking(
    customer_token: str,
    service_id: int,
    customer_label: str,
    run_id: str,
) -> dict[str, Any]:
    preferred_date = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    payload = {
        "service_id": service_id,
        "address": f"{customer_label} Integration Street",
        "problem_description": f"Integration test request {run_id} for {customer_label}",
        "preferred_date": preferred_date,
    }
    response = request(
        f"{customer_label} creates repair request",
        "POST",
        f"{BOOKING_URL}/repair-requests",
        201,
        required=True,
        json=payload,
        headers=bearer(customer_token),
    )
    data = response_json(response, f"{customer_label} booking response")
    required_fields = ("booking_code", "status", "payment_status", "estimated_price")
    if any(field not in data for field in required_fields):
        check(f"{customer_label} booking response schema", False,
              f"missing fields: {[f for f in required_fields if f not in data]}")
        raise IntegrationAbort("booking creation response is incomplete")
    check(f"{customer_label} booking starts PENDING/UNPAID",
          data.get("status") == "PENDING" and data.get("payment_status") == "UNPAID")
    check(f"{customer_label} booking stores positive catalog price",
          isinstance(data.get("estimated_price"), int) and data["estimated_price"] > 0)
    return data


def find_admin_booking_id(admin_token: str, customer_name: str, status: str) -> int:
    response = request(
        f"Admin lists {status} bookings",
        "GET",
        f"{BOOKING_URL}/admin/repair-requests",
        200,
        required=True,
        params={"status": status},
        headers=bearer(admin_token),
    )
    data = response_json(response, "admin booking list")
    bookings = data.get("bookings")
    if not isinstance(bookings, list):
        check("admin booking list schema", False, "bookings must be a list")
        raise IntegrationAbort("invalid admin booking list")

    matches = [row for row in bookings
               if isinstance(row, dict) and row.get("customer_name") == customer_name]
    if len(matches) != 1:
        check("new booking can be uniquely identified in admin list", False,
              f"expected 1 matching {status} booking for {customer_name!r}, found {len(matches)}")
        raise IntegrationAbort("could not uniquely identify integration booking")
    booking_id = matches[0].get("id")
    if not isinstance(booking_id, int):
        check("admin booking has numeric id", False)
        raise IntegrationAbort("admin booking ID is invalid")
    check("new booking can be uniquely identified in admin list", True)
    return booking_id


def confirm_booking(admin_token: str, booking_id: int) -> None:
    response = request(
        "Admin confirms pending booking",
        "PATCH",
        f"{BOOKING_URL}/admin/repair-requests/{booking_id}/status",
        200,
        required=True,
        json={"status": "CONFIRMED"},
        headers=bearer(admin_token),
    )
    data = response_json(response, "admin confirmation response")
    check("admin confirmation changes status to CONFIRMED",
          data.get("status") == "CONFIRMED" and data.get("payment_status") == "UNPAID")


def pay_booking(customer_token: str, booking_code: str, expected_amount: int) -> None:
    response = request(
        "Customer pays confirmed booking",
        "POST",
        f"{BOOKING_URL}/repair-requests/{booking_code}/pay",
        200,
        required=True,
        headers=bearer(customer_token),
    )
    data = response_json(response, "payment response")
    check("payment records the catalog price", data.get("payment_status") == "PAID"
          and data.get("paid_amount") == expected_amount)


def assert_health() -> None:
    for service_name, base_url in (
        ("Service Catalog", CATALOG_URL),
        ("Booking Management", BOOKING_URL),
        ("Identity & Access", IDENTITY_URL),
    ):
        request(f"{service_name} health", "GET", f"{base_url}/health", 200, required=True)


def test_password_reset(customer_email: str, old_password: str, old_token: str) -> None:
    if not IDENTITY_LOG_FILE:
        print("SKIP  password reset E2E (IDENTITY_LOG_FILE is not set)")
        return

    log_path = Path(IDENTITY_LOG_FILE)
    if not log_path.is_file():
        check("password reset log file exists", False, str(log_path))
        return

    offset = log_path.stat().st_size
    response = request(
        "Forgot-password returns generic response",
        "POST",
        f"{IDENTITY_URL}/auth/forgot-password",
        200,
        json={"email": customer_email},
    )
    if response is None:
        return
    data = response_json(response, "forgot-password response")
    check("forgot-password response does not reveal reset token",
          "token" not in str(data).lower())

    token_match = None
    for _ in range(20):
        time.sleep(0.25)
        try:
            with log_path.open("r", encoding="utf-8", errors="replace") as log_file:
                log_file.seek(offset)
                new_output = log_file.read()
        except OSError as exc:
            check("read development reset-token log", False, exc.__class__.__name__)
            return
        token_match = re.search(r"Password reset token: (\S+)", new_output)
        if token_match:
            break

    if not check("development reset token was written to service log", token_match is not None):
        return

    reset_token = token_match.group(1)
    new_password = "HomeFixReset123!"
    response = request(
        "Password reset succeeds",
        "POST",
        f"{IDENTITY_URL}/auth/reset-password",
        200,
        json={"token": reset_token, "new_password": new_password},
    )
    if response is None:
        return

    request(
        "Password reset invalidates existing access JWT",
        "GET",
        f"{IDENTITY_URL}/auth/verify",
        401,
        headers=bearer(old_token),
    )
    request(
        "Old password is rejected after reset",
        "POST",
        f"{IDENTITY_URL}/auth/login",
        401,
        json={"email": customer_email, "password": old_password},
    )
    request(
        "New password works after reset",
        "POST",
        f"{IDENTITY_URL}/auth/login",
        200,
        json={"email": customer_email, "password": new_password},
    )
    request(
        "Reset token cannot be reused",
        "POST",
        f"{IDENTITY_URL}/auth/reset-password",
        400,
        json={"token": reset_token, "new_password": "AnotherPassword123!"},
    )


def main() -> int:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    customer_a_name = f"Integration Customer A {run_id}"
    customer_b_name = f"Integration Customer B {run_id}"
    admin_name = f"Integration Admin {run_id}"
    provider_name = f"Integration Provider {run_id}"

    customer_a_email = f"customer.a.{run_id}@example.test"
    customer_b_email = f"customer.b.{run_id}@example.test"
    admin_email = f"admin.{run_id}@example.test"
    provider_email = f"provider.{run_id}@example.test"

    customer_password = "Customer123!"
    admin_password = "Admin123!"
    provider_password = "Provider123!"

    try:
        require_config()
        assert_health()

        # 1. Discover an available service dynamically; never assume ID=1.
        catalog_response = request(
            "Catalog returns service list",
            "GET",
            f"{CATALOG_URL}/services",
            200,
            required=True,
        )
        catalog_data = response_json(catalog_response, "catalog service list")
        services = catalog_data.get("services")
        if not isinstance(services, list):
            check("catalog service list schema", False, "services must be a list")
            raise IntegrationAbort("invalid catalog response")
        available_services = [
            item for item in services
            if isinstance(item, dict)
            and item.get("is_available") is True
            and isinstance(item.get("id"), int)
        ]
        if not available_services:
            check("Catalog has an available service", False)
            raise IntegrationAbort("no available catalog service")
        service = available_services[0]
        service_id = service["id"]
        check("Catalog has an available service", True)

        # 2. Register all account roles. Customer registration attempts to
        #    submit ADMIN, and the response must still be CUSTOMER.
        response = request(
            "Customer registration",
            "POST",
            f"{IDENTITY_URL}/auth/register",
            201,
            required=True,
            json={
                "full_name": customer_a_name,
                "email": customer_a_email,
                "phone": "09120000000",
                "password": customer_password,
                "role": "ADMIN",
            },
        )
        data = response_json(response, "customer registration response")
        check("Public registration cannot assign privileged role", data.get("role") == "CUSTOMER")

        request(
            "Second customer registration",
            "POST",
            f"{IDENTITY_URL}/auth/register",
            201,
            required=True,
            json={
                "full_name": customer_b_name,
                "email": customer_b_email,
                "phone": "09120000002",
                "password": customer_password,
            },
        )

        request(
            "Admin registration",
            "POST",
            f"{IDENTITY_URL}/auth/admin/register",
            201,
            required=True,
            json={"full_name": admin_name, "email": admin_email, "password": admin_password},
            headers={"X-Admin-Registration-Key": ADMIN_KEY},
        )
        request(
            "Provider registration",
            "POST",
            f"{IDENTITY_URL}/auth/provider/register",
            201,
            required=True,
            json={
                "full_name": provider_name,
                "email": provider_email,
                "phone": "09120000001",
                "password": provider_password,
            },
            headers={"X-Provider-Registration-Key": PROVIDER_KEY},
        )

        # 3. Shared login API for each role and actual Identity verification.
        customer_a_token = login(customer_a_email, customer_password, "CUSTOMER", "Customer A")
        customer_b_token = login(customer_b_email, customer_password, "CUSTOMER", "Customer B")
        admin_token = login(admin_email, admin_password, "ADMIN")
        provider_token = login(provider_email, provider_password, "PROVIDER")

        verify_response = request(
            "Identity verifies customer access token",
            "GET",
            f"{IDENTITY_URL}/auth/verify",
            200,
            required=True,
            headers=bearer(customer_a_token),
        )
        verify_data = response_json(verify_response, "identity verify response")
        check("Identity verification returns CUSTOMER role", verify_data.get("role") == "CUSTOMER")

        # 4. Create first booking, test ownership and forbidden role access.
        first_booking = create_booking(customer_a_token, service_id, customer_a_name, run_id)
        first_code = first_booking["booking_code"]
        first_admin_id = find_admin_booking_id(admin_token, customer_a_name, "PENDING")

        request(
            "Another customer cannot view this booking",
            "GET",
            f"{BOOKING_URL}/repair-requests/{first_code}",
            403,
            headers=bearer(customer_b_token),
        )
        request(
            "Admin cannot use customer booking endpoint",
            "GET",
            f"{BOOKING_URL}/repair-requests/{first_code}",
            403,
            headers=bearer(admin_token),
        )
        request(
            "Provider cannot use customer booking endpoint",
            "GET",
            f"{BOOKING_URL}/repair-requests/{first_code}",
            403,
            headers=bearer(provider_token),
        )
        request(
            "Customer cannot use admin endpoint",
            "GET",
            f"{BOOKING_URL}/admin/repair-requests",
            403,
            headers=bearer(customer_a_token),
        )
        request(
            "Provider cannot use admin endpoint",
            "GET",
            f"{BOOKING_URL}/admin/repair-requests",
            403,
            headers=bearer(provider_token),
        )
        request(
            "Customer cannot use provider endpoint",
            "GET",
            f"{BOOKING_URL}/provider/repair-requests",
            403,
            headers=bearer(customer_a_token),
        )
        request(
            "Admin cannot use provider endpoint",
            "GET",
            f"{BOOKING_URL}/provider/repair-requests",
            403,
            headers=bearer(admin_token),
        )
        request(
            "Missing Bearer token is rejected",
            "GET",
            f"{BOOKING_URL}/admin/repair-requests",
            401,
        )
        request(
            "Invalid Bearer token is rejected",
            "GET",
            f"{BOOKING_URL}/admin/repair-requests",
            401,
            headers=bearer("invalid.jwt.token"),
        )

        # Payment must not be possible before Admin confirmation.
        request(
            "Payment before Admin confirmation is rejected",
            "POST",
            f"{BOOKING_URL}/repair-requests/{first_code}/pay",
            409,
            headers=bearer(customer_a_token),
        )
        confirm_booking(admin_token, first_admin_id)
        request(
            "Duplicate Admin confirmation is rejected",
            "PATCH",
            f"{BOOKING_URL}/admin/repair-requests/{first_admin_id}/status",
            409,
            json={"status": "CONFIRMED"},
            headers=bearer(admin_token),
        )
        pay_booking(customer_a_token, first_code, first_booking["estimated_price"])
        request(
            "Duplicate payment is rejected",
            "POST",
            f"{BOOKING_URL}/repair-requests/{first_code}/pay",
            409,
            headers=bearer(customer_a_token),
        )

        # Completion branch.
        response = request(
            "Customer completes paid booking",
            "POST",
            f"{BOOKING_URL}/repair-requests/{first_code}/complete",
            200,
            required=True,
            headers=bearer(customer_a_token),
        )
        data = response_json(response, "completion response")
        check("Completed booking has COMPLETED/PAID state",
              data.get("status") == "COMPLETED" and data.get("payment_status") == "PAID")
        request(
            "Completed booking cannot be cancelled by customer",
            "POST",
            f"{BOOKING_URL}/repair-requests/{first_code}/cancel",
            409,
            json={"reason": "Should not be allowed after completion"},
            headers=bearer(customer_a_token),
        )

        # 5. Provider refund branch. Use a distinct customer name so the
        #    Admin list can identify this run's record without fixed IDs.
        provider_booking = create_booking(customer_b_token, service_id, customer_b_name, run_id)
        provider_code = provider_booking["booking_code"]
        provider_booking_id = find_admin_booking_id(admin_token, customer_b_name, "PENDING")
        confirm_booking(admin_token, provider_booking_id)

        before_paid = request(
            "Provider list is accessible to PROVIDER",
            "GET",
            f"{BOOKING_URL}/provider/repair-requests",
            200,
            required=True,
            headers=bearer(provider_token),
        )
        before_data = response_json(before_paid, "provider booking list before payment")
        before_rows = before_data.get("bookings")
        if not isinstance(before_rows, list):
            check("Provider queue response schema before payment", False,
                  "bookings must be a list")
            raise IntegrationAbort("invalid provider queue response")
        check("Unpaid booking is not visible in provider queue",
              not any(row.get("id") == provider_booking_id for row in before_rows
                      if isinstance(row, dict)))

        pay_booking(customer_b_token, provider_code, provider_booking["estimated_price"])
        after_paid = request(
            "Provider queue returns paid confirmed bookings",
            "GET",
            f"{BOOKING_URL}/provider/repair-requests",
            200,
            required=True,
            headers=bearer(provider_token),
        )
        after_data = response_json(after_paid, "provider booking list after payment")
        after_rows = after_data.get("bookings")
        if not isinstance(after_rows, list):
            check("Provider queue response schema after payment", False,
                  "bookings must be a list")
            raise IntegrationAbort("invalid provider queue response")
        check("Paid confirmed booking appears in shared provider queue",
              any(row.get("id") == provider_booking_id for row in after_rows
                  if isinstance(row, dict)))

        provider_cancel = request(
            "Provider cancels paid booking",
            "POST",
            f"{BOOKING_URL}/provider/repair-requests/{provider_booking_id}/cancel",
            200,
            required=True,
            json={"reason": "Integration technician unavailable"},
            headers=bearer(provider_token),
        )
        provider_cancel_data = response_json(provider_cancel, "provider cancellation response")
        expected_refund = provider_booking["estimated_price"]
        check("Provider cancellation performs full simulated refund",
              provider_cancel_data.get("status") == "CANCELLED_BY_PROVIDER"
              and provider_cancel_data.get("payment_status") == "REFUNDED"
              and provider_cancel_data.get("refund_amount") == expected_refund)
        request(
            "Provider cannot refund the same booking twice",
            "POST",
            f"{BOOKING_URL}/provider/repair-requests/{provider_booking_id}/cancel",
            409,
            json={"reason": "Duplicate cancellation"},
            headers=bearer(provider_token),
        )

        # 6. Customer paid-cancellation branch with a full simulated refund.
        customer_cancel_booking = create_booking(
            customer_a_token, service_id, customer_a_name, run_id
        )
        customer_cancel_code = customer_cancel_booking["booking_code"]
        customer_cancel_id = find_admin_booking_id(admin_token, customer_a_name, "PENDING")
        confirm_booking(admin_token, customer_cancel_id)
        pay_booking(
            customer_a_token,
            customer_cancel_code,
            customer_cancel_booking["estimated_price"],
        )
        customer_cancel = request(
            "Customer cancels paid booking",
            "POST",
            f"{BOOKING_URL}/repair-requests/{customer_cancel_code}/cancel",
            200,
            required=True,
            json={"reason": "Integration customer cancellation"},
            headers=bearer(customer_a_token),
        )
        customer_cancel_data = response_json(customer_cancel, "customer cancellation response")
        check("Customer cancellation performs full simulated refund",
              customer_cancel_data.get("status") == "CANCELLED_BY_CUSTOMER"
              and customer_cancel_data.get("payment_status") == "REFUNDED"
              and customer_cancel_data.get("refund_amount") == customer_cancel_booking["estimated_price"])

        # 7. Customer unpaid-cancellation branch.
        unpaid_booking = create_booking(customer_a_token, service_id, customer_a_name, run_id)
        unpaid_cancel = request(
            "Customer cancels unpaid pending booking",
            "POST",
            f"{BOOKING_URL}/repair-requests/{unpaid_booking['booking_code']}/cancel",
            200,
            required=True,
            json={"reason": "Integration unpaid cancellation"},
            headers=bearer(customer_a_token),
        )
        unpaid_data = response_json(unpaid_cancel, "unpaid cancellation response")
        check("Unpaid cancellation does not issue refund",
              unpaid_data.get("status") == "CANCELLED_BY_CUSTOMER"
              and unpaid_data.get("payment_status") == "UNPAID"
              and unpaid_data.get("refund_amount") is None)

        # 8. Optional development-only password reset end-to-end check.
        test_password_reset(customer_a_email, customer_password, customer_a_token)

    except IntegrationAbort as exc:
        print(f"\nABORTED: {exc}")

    print("\n---------------- Integration Summary ----------------")
    print(f"Passed checks: {checks_passed}")
    print(f"Failed checks: {len(failures)}")
    if failures:
        for failure in failures:
            print(f"  - {failure}")
        print("INTEGRATION FAILED")
        return 1

    print("INTEGRATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
