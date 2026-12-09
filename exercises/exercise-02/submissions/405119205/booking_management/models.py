from datetime import datetime, timezone

from .database import db

BOOKING_STATUSES = (
    "PENDING",
    "CONFIRMED",
    "COMPLETED",
    "CANCELLED_BY_CUSTOMER",
    "CANCELLED_BY_PROVIDER",
)
PAYMENT_STATUSES = ("UNPAID", "PAID", "REFUNDED")
TERMINAL_BOOKING_STATUSES = (
    "COMPLETED",
    "CANCELLED_BY_CUSTOMER",
    "CANCELLED_BY_PROVIDER",
)


def utc_now_naive():
    """Return the current UTC time as a naive datetime for SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_code = db.Column(db.String(64), nullable=False, unique=True, index=True)
    customer_id = db.Column(db.Integer, nullable=False, index=True)
    service_id = db.Column(db.Integer, nullable=False)
    service_name = db.Column(db.String(120), nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    problem_description = db.Column(db.Text, nullable=False)
    preferred_date = db.Column(db.DateTime, nullable=False)
    estimated_price = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(24), nullable=False, default="PENDING")
    payment_status = db.Column(db.String(16), nullable=False, default="UNPAID")
    paid_amount = db.Column(db.Integer, nullable=True)
    paid_at = db.Column(db.DateTime, nullable=True)
    refund_amount = db.Column(db.Integer, nullable=True)
    refunded_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    cancellation_reason = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now_naive)

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('PENDING', 'CONFIRMED', 'COMPLETED', "
            "'CANCELLED_BY_CUSTOMER', 'CANCELLED_BY_PROVIDER')",
            name="ck_bookings_status",
        ),
        db.CheckConstraint(
            "payment_status IN ('UNPAID', 'PAID', 'REFUNDED')",
            name="ck_bookings_payment_status",
        ),
        db.CheckConstraint(
            "estimated_price > 0", name="ck_bookings_estimated_price_positive"
        ),
        db.CheckConstraint(
            "paid_amount IS NULL OR paid_amount >= 0",
            name="ck_bookings_paid_amount_non_negative",
        ),
        db.CheckConstraint(
            "refund_amount IS NULL OR refund_amount >= 0",
            name="ck_bookings_refund_amount_non_negative",
        ),
    )

    def __repr__(self):
        return f"<Booking {self.id} {self.status}/{self.payment_status}>"
