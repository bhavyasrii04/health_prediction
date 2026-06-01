import logging
import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from app.config import get_config
from app.errors import register_error_handlers
from app.extensions import db

load_dotenv()


def configure_logging(app):
    level = logging.DEBUG if app.debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(config or get_config())

    configure_logging(app)

    origins = app.config.get("CORS_ORIGINS", "*")
    if origins != "*":
        origins = [o.strip() for o in origins.split(",") if o.strip()]

    CORS(app, resources={r"/*": {"origins": origins}})

    db.init_app(app)
    register_error_handlers(app)

    from app.api import patients_bp, prediction_bp

    app.register_blueprint(patients_bp)
    app.register_blueprint(prediction_bp)

    @app.route("/health", methods=["GET"])
    def health_check():
        from app.utils.responses import success_response

        return success_response(
            {
                "status": "ok",
                "environment": os.getenv("FLASK_ENV", "development"),
            }
        )

    with app.app_context():
        from app.models import Patient  # noqa: F401

        db.create_all()

    return app
