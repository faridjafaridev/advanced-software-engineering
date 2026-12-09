from datetime import timezone

from marshmallow import EXCLUDE, Schema, fields, validate

from .models import BOOKING_STATUSES, PAYMENT_STATUSES


class UTCDateTime(fields.DateTime):
    """Serialize stored naive UTC datetimes as ISO 8601 with a trailing Z."""

    def _serialize(self, value, attr, obj, **kwargs):
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


class ErrorDetailSchema(Schema):
    code = fields.Str()
    message = fields.Str()


class ErrorSchema(Schema):
    error = fields.Nested(ErrorDetailSchema)


class HealthSchema(Schema):
    status = fields.Str()
    service = fields.Str()


class BookingCreateSchema(Schema):
    service_id = fields.Int(required=True)
    address = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    problem_description = fields.Str(
        required=True, validate=validate.Length(min=1, max=2000)
    )
    preferred_date = fields.DateTime(required=True)

    class Meta:
        # Customer identity comes from the verified JWT, never the body.
        unknown = EXCLUDE


class BookingCreatedSchema(Schema):
    booking_code = fields.Str()
    status = fields.Str()
    payment_status = fields.Str()
    service_name = fields.Str()
    estimated_price = fields.Int()
    preferred_date = UTCDateTime()
    created_at = UTCDateTime()


class BookingTrackSchema(Schema):
    booking_code = fields.Str()
    service_name = fields.Str()
    customer_name = fields.Str()
    address = fields.Str()
    problem_description = fields.Str()
    estimated_price = fields.Int()
    preferred_date = UTCDateTime()
    status = fields.Str()
    payment_status = fields.Str()
    paid_amount = fields.Int(allow_none=True)
    paid_at = UTCDateTime(allow_none=True)
    refund_amount = fields.Int(allow_none=True)
    refunded_at = UTCDateTime(allow_none=True)
    completed_at = UTCDateTime(allow_none=True)
    cancelled_at = UTCDateTime(allow_none=True)
    cancellation_reason = fields.Str(allow_none=True)
    created_at = UTCDateTime()


class PaymentResultSchema(Schema):
    booking_code = fields.Str()
    status = fields.Str()
    payment_status = fields.Str()
    paid_amount = fields.Int()
    paid_at = UTCDateTime()
    simulated = fields.Bool()


class CompletionResultSchema(Schema):
    booking_code = fields.Str()
    status = fields.Str()
    payment_status = fields.Str()
    completed_at = UTCDateTime()


class CustomerCancelSchema(Schema):
    reason = fields.Str(
        load_default="Cancelled by customer", validate=validate.Length(max=500)
    )


class CancelResultSchema(Schema):
    booking_code = fields.Str()
    status = fields.Str()
    payment_status = fields.Str()
    refund_amount = fields.Int(allow_none=True)
    refunded_at = UTCDateTime(allow_none=True)
    cancellation_reason = fields.Str(allow_none=True)
    simulated_refund = fields.Bool()


class AdminListQuerySchema(Schema):
    status = fields.Str(validate=validate.OneOf(BOOKING_STATUSES))


class AdminBookingSchema(Schema):
    id = fields.Int()
    service_name = fields.Str()
    customer_name = fields.Str()
    phone = fields.Str()
    status = fields.Str()
    payment_status = fields.Str()
    estimated_price = fields.Int()
    paid_amount = fields.Int(allow_none=True)
    refund_amount = fields.Int(allow_none=True)
    preferred_date = UTCDateTime()
    created_at = UTCDateTime()


class AdminBookingListSchema(Schema):
    bookings = fields.Nested(AdminBookingSchema, many=True)


class AdminStatusUpdateSchema(Schema):
    status = fields.Str(
        required=True, validate=validate.OneOf(BOOKING_STATUSES)
    )


class AdminStatusResultSchema(Schema):
    id = fields.Int()
    status = fields.Str()
    payment_status = fields.Str()


class ProviderListQuerySchema(Schema):
    service_id = fields.Int()
    preferred_date = fields.Date()


class ProviderBookingSchema(Schema):
    id = fields.Int()
    service_id = fields.Int()
    service_name = fields.Str()
    customer_name = fields.Str()
    phone = fields.Str()
    address = fields.Str()
    problem_description = fields.Str()
    preferred_date = UTCDateTime()
    estimated_price = fields.Int()
    status = fields.Str()
    payment_status = fields.Str()


class ProviderBookingListSchema(Schema):
    bookings = fields.Nested(ProviderBookingSchema, many=True)


class ProviderCancelSchema(Schema):
    reason = fields.Str(
        required=True, validate=validate.Length(min=1, max=500)
    )


class ProviderCancelResultSchema(Schema):
    booking_id = fields.Int()
    status = fields.Str()
    payment_status = fields.Str()
    refund_amount = fields.Int(allow_none=True)
    refunded_at = UTCDateTime(allow_none=True)
    cancellation_reason = fields.Str(allow_none=True)
    simulated_refund = fields.Bool()
    message = fields.Str()
