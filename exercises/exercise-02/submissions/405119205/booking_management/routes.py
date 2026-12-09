import secrets
from datetime import datetime, time, timedelta, timezone

from flask import g
from flask_smorest import Blueprint
from sqlalchemy import update

from .auth import admin_required, customer_required, provider_required
from .catalog_client import CatalogUnavailable, ServiceNotFound, fetch_service
from .database import db
from .errors import ApiError
from .models import (
    Booking,
    TERMINAL_BOOKING_STATUSES,
    utc_now_naive,
)
from .schemas import (
    AdminBookingListSchema,
    AdminListQuerySchema,
    AdminStatusResultSchema,
    AdminStatusUpdateSchema,
    BookingCreateSchema,
    BookingCreatedSchema,
    BookingTrackSchema,
    CancelResultSchema,
    CompletionResultSchema,
    CustomerCancelSchema,
    HealthSchema,
    PaymentResultSchema,
    ProviderBookingListSchema,
    ProviderCancelResultSchema,
    ProviderCancelSchema,
    ProviderListQuerySchema,
)

bp = Blueprint(
    "repair-requests",
    __name__,
    description="HomeFix repair requests and booking management",
)


@bp.route("/health", methods=["GET"])
@bp.response(200, HealthSchema)
def health():
    return {"status": "ok", "service": "booking-management"}


def _get_booking_by_code(booking_code):
    booking = db.session.scalar(
        db.select(Booking).where(Booking.booking_code == booking_code)
    )
    if booking is None:
        raise ApiError(404, "BOOKING_NOT_FOUND", "Booking does not exist.")
    return booking


def _get_booking_by_id(booking_id):
    booking = db.session.get(Booking, booking_id)
    if booking is None:
        raise ApiError(404, "BOOKING_NOT_FOUND", "Booking does not exist.")
    return booking


def _get_owned_booking(booking_code):
    booking = _get_booking_by_code(booking_code)
    if booking.customer_id != g.current_account["account_id"]:
        raise ApiError(
            403,
            "BOOKING_FORBIDDEN",
            "This booking belongs to another customer.",
        )
    return booking


def _normalize_preferred_date(value):
    if value.tzinfo is None:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "preferred_date must be an ISO 8601 datetime with a timezone.",
        )
    utc_value = value.astimezone(timezone.utc)
    if utc_value <= datetime.now(timezone.utc):
        raise ApiError(
            422, "VALIDATION_ERROR", "preferred_date must be in the future."
        )
    return utc_value.replace(tzinfo=None)


def _new_booking_code():
    for _ in range(5):
        code = secrets.token_urlsafe(16)
        exists = db.session.scalar(
            db.select(Booking.id).where(Booking.booking_code == code)
        )
        if exists is None:
            return code
    raise ApiError(
        500, "INTERNAL_ERROR", "Could not generate a unique booking code."
    )


def _atomic_update(booking, expected_status, expected_payment_status, values):
    result = db.session.execute(
        update(Booking)
        .where(
            Booking.id == booking.id,
            Booking.status == expected_status,
            Booking.payment_status == expected_payment_status,
        )
        .values(**values)
    )
    if result.rowcount != 1:
        db.session.rollback()
        raise ApiError(
            409,
            "INVALID_STATE",
            "The booking state changed. Please refresh and try again.",
        )
    db.session.commit()


@bp.route("/repair-requests", methods=["POST"])
@bp.arguments(BookingCreateSchema)
@bp.response(201, BookingCreatedSchema)
@bp.doc(security=[{"BearerAuth": []}])
@customer_required
def create_booking(data):
    preferred_date = _normalize_preferred_date(data["preferred_date"])
    account = g.current_account

    try:
        service = fetch_service(data["service_id"])
    except ServiceNotFound:
        raise ApiError(404, "SERVICE_NOT_FOUND", "Service does not exist.")
    except CatalogUnavailable:
        raise ApiError(
            503,
            "CATALOG_UNAVAILABLE",
            "Service Catalog is unavailable. Please try again later.",
        )

    if not service["is_available"]:
        raise ApiError(
            409, "SERVICE_UNAVAILABLE", "This service is not available."
        )

    booking = Booking(
        booking_code=_new_booking_code(),
        customer_id=account["account_id"],
        service_id=service["id"],
        service_name=service["name"],
        customer_name=account["full_name"],
        phone=account["phone"] or "",
        address=data["address"].strip(),
        problem_description=data["problem_description"].strip(),
        preferred_date=preferred_date,
        estimated_price=service["base_price"],
        status="PENDING",
        payment_status="UNPAID",
    )
    db.session.add(booking)
    db.session.commit()
    return booking


@bp.route("/repair-requests/<string:booking_code>", methods=["GET"])
@bp.response(200, BookingTrackSchema)
@bp.doc(security=[{"BearerAuth": []}])
@customer_required
def track_booking(booking_code):
    return _get_owned_booking(booking_code)


@bp.route("/repair-requests/<string:booking_code>/pay", methods=["POST"])
@bp.response(200, PaymentResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@customer_required
def pay_booking(booking_code):
    booking = _get_owned_booking(booking_code)

    if booking.status != "CONFIRMED":
        raise ApiError(
            409,
            "PAYMENT_NOT_ALLOWED",
            "Payment is allowed only after the booking is confirmed.",
        )
    if booking.payment_status != "UNPAID":
        raise ApiError(
            409, "ALREADY_PAID", "This booking is already paid or refunded."
        )

    paid_at = utc_now_naive()
    _atomic_update(
        booking,
        "CONFIRMED",
        "UNPAID",
        {
            "payment_status": "PAID",
            "paid_amount": booking.estimated_price,
            "paid_at": paid_at,
        },
    )
    updated = _get_booking_by_code(booking_code)
    return {
        "booking_code": updated.booking_code,
        "status": updated.status,
        "payment_status": updated.payment_status,
        "paid_amount": updated.paid_amount,
        "paid_at": updated.paid_at,
        "simulated": True,
    }


@bp.route("/repair-requests/<string:booking_code>/complete", methods=["POST"])
@bp.response(200, CompletionResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@customer_required
def complete_booking(booking_code):
    booking = _get_owned_booking(booking_code)

    if booking.status == "COMPLETED":
        raise ApiError(409, "ALREADY_COMPLETED", "Booking is already completed.")
    if booking.status != "CONFIRMED":
        raise ApiError(
            409, "INVALID_STATE", "Only a confirmed booking can be completed."
        )
    if booking.payment_status != "PAID":
        raise ApiError(
            409, "PAYMENT_REQUIRED", "Booking must be paid before completion."
        )

    completed_at = utc_now_naive()
    _atomic_update(
        booking,
        "CONFIRMED",
        "PAID",
        {"status": "COMPLETED", "completed_at": completed_at},
    )
    updated = _get_booking_by_code(booking_code)
    return {
        "booking_code": updated.booking_code,
        "status": updated.status,
        "payment_status": updated.payment_status,
        "completed_at": updated.completed_at,
    }


@bp.route("/repair-requests/<string:booking_code>/cancel", methods=["POST"])
@bp.arguments(CustomerCancelSchema, required=False)
@bp.response(200, CancelResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@customer_required
def cancel_booking(data, booking_code):
    booking = _get_owned_booking(booking_code)
    reason = (data.get("reason") or "Cancelled by customer").strip()
    if not reason:
        reason = "Cancelled by customer"

    if booking.status in TERMINAL_BOOKING_STATUSES:
        raise ApiError(
            409, "INVALID_STATE", "This booking can no longer be cancelled."
        )

    cancelled_at = utc_now_naive()

    if booking.status in ("PENDING", "CONFIRMED") and booking.payment_status == "UNPAID":
        _atomic_update(
            booking,
            booking.status,
            "UNPAID",
            {
                "status": "CANCELLED_BY_CUSTOMER",
                "cancelled_at": cancelled_at,
                "cancellation_reason": reason,
            },
        )
    elif booking.status == "CONFIRMED" and booking.payment_status == "PAID":
        if booking.paid_amount is None:
            raise ApiError(
                409, "INVALID_STATE", "Paid amount is missing for this booking."
            )
        _atomic_update(
            booking,
            "CONFIRMED",
            "PAID",
            {
                "status": "CANCELLED_BY_CUSTOMER",
                "payment_status": "REFUNDED",
                "refund_amount": booking.paid_amount,
                "refunded_at": cancelled_at,
                "cancelled_at": cancelled_at,
                "cancellation_reason": reason,
            },
        )
    else:
        raise ApiError(
            409, "INVALID_STATE", "This booking cannot be cancelled in its current state."
        )

    updated = _get_booking_by_code(booking_code)
    return {
        "booking_code": updated.booking_code,
        "status": updated.status,
        "payment_status": updated.payment_status,
        "refund_amount": updated.refund_amount,
        "refunded_at": updated.refunded_at,
        "cancellation_reason": updated.cancellation_reason,
        "simulated_refund": updated.payment_status == "REFUNDED",
    }


@bp.route("/admin/repair-requests", methods=["GET"])
@bp.arguments(AdminListQuerySchema, location="query")
@bp.response(200, AdminBookingListSchema)
@bp.doc(security=[{"BearerAuth": []}])
@admin_required
def admin_list_bookings(query):
    statement = db.select(Booking).order_by(Booking.created_at.desc())
    if query.get("status"):
        statement = statement.where(Booking.status == query["status"])
    bookings = db.session.scalars(statement).all()
    return {"bookings": bookings}


@bp.route("/admin/repair-requests/<int:booking_id>/status", methods=["PATCH"])
@bp.arguments(AdminStatusUpdateSchema)
@bp.response(200, AdminStatusResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@admin_required
def admin_update_status(data, booking_id):
    booking = _get_booking_by_id(booking_id)

    if data["status"] != "CONFIRMED":
        raise ApiError(
            409,
            "INVALID_STATUS_TRANSITION",
            "Administrators may only confirm pending bookings.",
        )
    if booking.status != "PENDING":
        raise ApiError(
            409,
            "INVALID_STATUS_TRANSITION",
            "Only a pending booking can be confirmed.",
        )

    _atomic_update(booking, "PENDING", "UNPAID", {"status": "CONFIRMED"})
    updated = _get_booking_by_id(booking_id)
    return {
        "id": updated.id,
        "status": updated.status,
        "payment_status": updated.payment_status,
    }


@bp.route("/provider/repair-requests", methods=["GET"])
@bp.arguments(ProviderListQuerySchema, location="query")
@bp.response(200, ProviderBookingListSchema)
@bp.doc(security=[{"BearerAuth": []}])
@provider_required
def provider_list_bookings(query):
    statement = (
        db.select(Booking)
        .where(Booking.status == "CONFIRMED", Booking.payment_status == "PAID")
        .order_by(Booking.preferred_date)
    )

    if query.get("service_id") is not None:
        statement = statement.where(Booking.service_id == query["service_id"])

    if query.get("preferred_date") is not None:
        day = query["preferred_date"]
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        statement = statement.where(
            Booking.preferred_date >= start, Booking.preferred_date < end
        )

    bookings = db.session.scalars(statement).all()
    return {"bookings": bookings}


@bp.route("/provider/repair-requests/<int:booking_id>/cancel", methods=["POST"])
@bp.arguments(ProviderCancelSchema)
@bp.response(200, ProviderCancelResultSchema)
@bp.doc(security=[{"BearerAuth": []}])
@provider_required
def provider_cancel_booking(data, booking_id):
    booking = _get_booking_by_id(booking_id)
    reason = data["reason"].strip()
    if not reason:
        raise ApiError(422, "VALIDATION_ERROR", "A cancellation reason is required.")

    if booking.status == "COMPLETED":
        raise ApiError(
            409, "INVALID_STATE", "A completed booking cannot be cancelled."
        )
    if booking.status in TERMINAL_BOOKING_STATUSES:
        raise ApiError(
            409, "INVALID_STATE", "This booking has already been cancelled."
        )
    if booking.status != "CONFIRMED" or booking.payment_status != "PAID":
        raise ApiError(
            409,
            "INVALID_STATE",
            "Provider cancellation requires a confirmed and paid booking.",
        )
    if booking.paid_amount is None:
        raise ApiError(409, "INVALID_STATE", "Paid amount is missing.")

    cancelled_at = utc_now_naive()
    _atomic_update(
        booking,
        "CONFIRMED",
        "PAID",
        {
            "status": "CANCELLED_BY_PROVIDER",
            "payment_status": "REFUNDED",
            "refund_amount": booking.paid_amount,
            "refunded_at": cancelled_at,
            "cancelled_at": cancelled_at,
            "cancellation_reason": reason,
        },
    )
    updated = _get_booking_by_id(booking_id)
    return {
        "booking_id": updated.id,
        "status": updated.status,
        "payment_status": updated.payment_status,
        "refund_amount": updated.refund_amount,
        "refunded_at": updated.refunded_at,
        "cancellation_reason": updated.cancellation_reason,
        "simulated_refund": True,
        "message": (
            "Booking cancelled by provider. A full simulated refund has been issued."
        ),
    }
