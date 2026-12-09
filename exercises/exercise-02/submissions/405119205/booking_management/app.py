import logging
import os
from pathlib import Path

from flask import Flask, Response
from flask_smorest import Api
from sqlalchemy import inspect, text

from .database import db
from .errors import register_error_handlers
from .routes import bp

SCALAR_HTML = """<!doctype html>
<html>
  <head>
    <title>HomeFix Booking Management API</title>
    <meta charset="utf-8" />
  </head>
  <body>
    <script id="api-reference" data-url="/openapi.json"></script>
    <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
  </body>
</html>
"""


def _upgrade_existing_database():
    """Add customer_id to bookings created by older HomeFix versions."""
    inspector = inspect(db.engine)
    if "bookings" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("bookings")}
    if "customer_id" not in columns:
        db.session.execute(
            text("ALTER TABLE bookings ADD COLUMN customer_id INTEGER")
        )
        db.session.commit()


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        {
            "API_TITLE": "HomeFix Booking Management",
            "API_VERSION": "v1",
            "OPENAPI_VERSION": "3.0.3",
            "OPENAPI_URL_PREFIX": "/",
            "OPENAPI_JSON_PATH": "openapi.json",
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "SERVICE_CATALOG_URL": os.getenv(
                "SERVICE_CATALOG_URL", "http://127.0.0.1:5001"
            ),
            "IDENTITY_SERVICE_URL": os.getenv(
                "IDENTITY_SERVICE_URL", "http://127.0.0.1:5003"
            ),
        }
    )
    if config:
        app.config.update(config)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        instance_dir = Path(__file__).resolve().parent / "instance"
        instance_dir.mkdir(parents=True, exist_ok=True)
        db_path = instance_dir / "bookings.db"
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path.as_posix()}"

    db.init_app(app)
    api = Api(app)
    api.spec.components.security_scheme(
        "BearerAuth",
        {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
    )
    api.register_blueprint(bp)
    register_error_handlers(app)

    @app.get("/docs")
    def docs():
        return Response(SCALAR_HTML, mimetype="text/html")

    with app.app_context():
        db.create_all()
        _upgrade_existing_database()

    return app


if __name__ == "__main__":
    # Werkzeug access logs include request paths, which contain booking codes.
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    app = create_app()
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5002")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
