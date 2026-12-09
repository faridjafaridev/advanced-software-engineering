from marshmallow import EXCLUDE, Schema, fields, validate

PASSWORD_RULES = validate.Length(min=8, max=128)


class ErrorDetailSchema(Schema):
    code = fields.Str()
    message = fields.Str()


class ErrorSchema(Schema):
    error = fields.Nested(ErrorDetailSchema)


class HealthSchema(Schema):
    status = fields.Str()
    service = fields.Str()


class AccountSchema(Schema):
    id = fields.Int()
    full_name = fields.Str()
    email = fields.Str()
    phone = fields.Str(allow_none=True)
    role = fields.Str()
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class CustomerRegistrationSchema(Schema):
    full_name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    email = fields.Email(required=True, validate=validate.Length(max=255))
    phone = fields.Str(required=True, validate=validate.Length(min=7, max=20))
    password = fields.Str(required=True, validate=PASSWORD_RULES)

    class Meta:
        # A client-supplied role (or any extra field) is silently ignored.
        unknown = EXCLUDE


class StaffRegistrationSchema(Schema):
    full_name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    email = fields.Email(required=True, validate=validate.Length(max=255))
    phone = fields.Str(
        load_default=None, allow_none=True, validate=validate.Length(min=7, max=20)
    )
    password = fields.Str(required=True, validate=PASSWORD_RULES)

    class Meta:
        unknown = EXCLUDE


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)


class LoginResultSchema(Schema):
    access_token = fields.Str()
    token_type = fields.Str()
    role = fields.Str()


class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    token = fields.Str(required=True, validate=validate.Length(min=1))
    new_password = fields.Str(required=True, validate=PASSWORD_RULES)


class MessageSchema(Schema):
    message = fields.Str()


class VerifyResultSchema(Schema):
    account_id = fields.Int()
    role = fields.Str()
    full_name = fields.Str()
    email = fields.Str()
    phone = fields.Str(allow_none=True)
