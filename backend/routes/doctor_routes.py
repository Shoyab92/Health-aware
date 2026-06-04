from flask import Blueprint

from backend.controllers import doctor_controller


doctor_bp = Blueprint("doctors", __name__)

doctor_bp.add_url_rule("/", view_func=doctor_controller.list_all, methods=["GET"])
doctor_bp.add_url_rule("/recommend", view_func=doctor_controller.recommend, methods=["GET", "POST"])
doctor_bp.add_url_rule("/", view_func=doctor_controller.create, methods=["POST"])
doctor_bp.add_url_rule("/<doctor_id>", view_func=doctor_controller.get_one, methods=["GET"])
doctor_bp.add_url_rule("/<doctor_id>", view_func=doctor_controller.update, methods=["PUT"])
doctor_bp.add_url_rule("/<doctor_id>", view_func=doctor_controller.delete, methods=["DELETE"])
