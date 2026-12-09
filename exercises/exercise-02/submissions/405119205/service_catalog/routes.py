from flask_smorest import Blueprint

from .database import db
from .errors import ApiError
from .models import Service
from .schemas import HealthSchema, ServiceListSchema, ServiceSchema

bp = Blueprint("catalog", __name__, description="HomeFix service catalog")


@bp.route("/health", methods=["GET"])
@bp.response(200, HealthSchema)
def health():
    return {"status": "ok", "service": "service-catalog"}


@bp.route("/services", methods=["GET"])
@bp.response(200, ServiceListSchema)
def list_services():
    services = db.session.scalars(
        db.select(Service)
        .where(Service.is_available.is_(True))
        .order_by(Service.id)
    ).all()
    return {"services": services}


@bp.route("/services/<int:service_id>", methods=["GET"])
@bp.response(200, ServiceSchema)
def get_service(service_id):
    service = db.session.get(Service, service_id)
    if service is None:
        raise ApiError(404, "SERVICE_NOT_FOUND", "Service does not exist.")
    return service
