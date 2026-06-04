from flask import Blueprint

from backend.controllers import analytics_controller


analytics_bp = Blueprint("analytics", __name__)
analytics_bp.add_url_rule("/dashboard", view_func=analytics_controller.dashboard, methods=["GET"])
