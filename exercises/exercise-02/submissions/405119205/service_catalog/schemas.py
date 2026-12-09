from marshmallow import Schema, fields


class ServiceSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()
    category = fields.Str()
    description = fields.Str()
    base_price = fields.Int()
    estimated_duration = fields.Int()
    is_available = fields.Bool()


class ServiceListSchema(Schema):
    services = fields.Nested(ServiceSchema, many=True)


class HealthSchema(Schema):
    status = fields.Str()
    service = fields.Str()


class ErrorDetailSchema(Schema):
    code = fields.Str()
    message = fields.Str()


class ErrorSchema(Schema):
    error = fields.Nested(ErrorDetailSchema)
