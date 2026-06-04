"""HealthAware backend package — Flask application factory."""
import os
from flask import Flask
from flask_cors import CORS

from backend.config.settings import Settings
from backend.config.database import Database
from backend.middleware.error_handler import register_error_handlers
from backend.routes import register_routes
from backend.seeders.disease_seeder import seed_default_diseases
from backend.seeders.doctor_seeder import seed_default_doctors
from backend.seeders.admin_seeder import seed_admin_user
from backend.utils.logger import get_logger


log = get_logger(__name__)


def create_app() -> Flask:
    """Build and configure a Flask app instance."""
    settings = Settings.load()

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    template_dir = os.path.join(base_dir, "templates")
    static_dir = os.path.join(base_dir, "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
    )
    app.config["SETTINGS"] = settings
    app.secret_key = settings.SECRET_KEY

    CORS(
        app,
        resources={r"/api/*": {"origins": settings.CORS_ORIGINS}},
        supports_credentials=True,
    )

    Database.connect(settings.MONGO_URI, settings.MONGO_DB)
    seed_default_diseases()
    seed_default_doctors()
    seed_admin_user(settings)

    register_routes(app)
    register_error_handlers(app)

    log.info(
        "HealthAware ready • db=%s • gemini=%s",
        settings.MONGO_DB,
        "on" if settings.GEMINI_API_KEY else "off (rule-based fallback)",
    )
    return app
