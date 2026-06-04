"""Route blueprint registration."""
from flask import Flask

from backend.routes.admin_routes import admin_bp
from backend.routes.analytics_routes import analytics_bp
from backend.routes.auth_routes import auth_bp
from backend.routes.chat_routes import chat_bp
from backend.routes.contact_routes import contact_bp
from backend.routes.disease_routes import disease_bp
from backend.routes.doctor_routes import doctor_bp
from backend.routes.page_routes import page_bp


def register_routes(app: Flask) -> None:
    app.register_blueprint(page_bp)
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(disease_bp, url_prefix="/api/diseases")
    app.register_blueprint(doctor_bp, url_prefix="/api/doctors")
    app.register_blueprint(contact_bp, url_prefix="/api/contact")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")
