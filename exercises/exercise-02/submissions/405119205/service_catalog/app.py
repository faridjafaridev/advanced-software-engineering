import os
from pathlib import Path

from flask import Flask, Response
from flask_smorest import Api

from .database import db
from .errors import register_error_handlers
from .routes import bp
from .seed import seed_services

SCALAR_HTML = """<!doctype html>
<html>
  <head>
    <title>HomeFix Service Catalog API</title>
    <meta charset="utf-8" />
  </head>
  <body>
    <script id="api-reference" data-url="/openapi.json"></script>
    <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
  </body>
</html>
"""


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        {
            "API_TITLE": "HomeFix Service Catalog",
            "API_VERSION": "v1",
            "OPENAPI_VERSION": "3.0.3",
            "OPENAPI_URL_PREFIX": "/",
            "OPENAPI_JSON_PATH": "openapi.json",
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        }
    )
    if config:
        app.config.update(config)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        instance_dir = Path(__file__).resolve().parent / "instance"
        instance_dir.mkdir(parents=True, exist_ok=True)
        db_path = instance_dir / "services.db"
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path.as_posix()}"

    db.init_app(app)
    api = Api(app)
    api.register_blueprint(bp)
    register_error_handlers(app)

    @app.get("/docs")
    def docs():
        return Response(SCALAR_HTML, mimetype="text/html")

    with app.app_context():
        db.create_all()
        seed_services()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5001")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
