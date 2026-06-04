from flask import Blueprint

from backend.controllers import disease_controller


disease_bp = Blueprint("diseases", __name__)

disease_bp.add_url_rule("/", view_func=disease_controller.list_all, methods=["GET"])
disease_bp.add_url_rule("/", view_func=disease_controller.create, methods=["POST"])
disease_bp.add_url_rule("/<disease_id>", view_func=disease_controller.get_one, methods=["GET"])
disease_bp.add_url_rule("/<disease_id>", view_func=disease_controller.update, methods=["PUT"])
disease_bp.add_url_rule("/<disease_id>", view_func=disease_controller.delete, methods=["DELETE"])
