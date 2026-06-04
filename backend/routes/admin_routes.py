from flask import Blueprint

from backend.controllers import admin_controller


admin_bp = Blueprint("admin", __name__)

admin_bp.add_url_rule("/stats", view_func=admin_controller.stats, methods=["GET"])
admin_bp.add_url_rule("/users", view_func=admin_controller.users, methods=["GET"])
admin_bp.add_url_rule("/chats", view_func=admin_controller.recent_chats, methods=["GET"])
