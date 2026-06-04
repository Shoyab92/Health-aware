from flask import Blueprint

from backend.controllers import chat_controller


chat_bp = Blueprint("chat", __name__)

chat_bp.add_url_rule("/ask", view_func=chat_controller.ask, methods=["POST"])
chat_bp.add_url_rule("/stream", view_func=chat_controller.stream_ask, methods=["POST"])
chat_bp.add_url_rule("/history", view_func=chat_controller.history, methods=["GET"])
chat_bp.add_url_rule("/history", view_func=chat_controller.clear_history, methods=["DELETE"])
chat_bp.add_url_rule("/<chat_id>", view_func=chat_controller.delete_one, methods=["DELETE"])
chat_bp.add_url_rule("/status", view_func=chat_controller.status, methods=["GET"])
