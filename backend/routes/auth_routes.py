from flask import Blueprint

from backend.controllers import auth_controller


auth_bp = Blueprint("auth", __name__)

auth_bp.add_url_rule("/signup", view_func=auth_controller.signup, methods=["POST"])
auth_bp.add_url_rule("/login", view_func=auth_controller.login, methods=["POST"])
auth_bp.add_url_rule("/logout", view_func=auth_controller.logout, methods=["POST"])
auth_bp.add_url_rule("/me", view_func=auth_controller.me, methods=["GET"])
