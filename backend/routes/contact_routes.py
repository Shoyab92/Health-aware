from flask import Blueprint

from backend.controllers import contact_controller


contact_bp = Blueprint("contact", __name__)

contact_bp.add_url_rule("/", view_func=contact_controller.submit, methods=["POST"])
contact_bp.add_url_rule("/", view_func=contact_controller.list_all, methods=["GET"])
contact_bp.add_url_rule("/<contact_id>", view_func=contact_controller.delete, methods=["DELETE"])
