"""Chat API handlers (REST + Server-Sent Events streaming)."""
import json

from flask import Response, request, stream_with_context

from backend.middleware.auth import api_login_required, current_user
from backend.services import chat_service, gemini_service
from backend.utils.responses import not_found, ok
from backend.utils.validators import validate_chat


@api_login_required
def ask():
    data = validate_chat(request.get_json(silent=True))
    user = current_user()
    record = chat_service.ask(
        user_id=user["_id"],
        message=data["message"],
        language=data["language"],
        mode=data["mode"],
    )
    return ok(record, message="Reply ready")


@api_login_required
def stream_ask():
    payload = request.get_json(silent=True) or {}
    data = validate_chat(payload)
    user = current_user()
    user_id = user["_id"]

    def generate():
        for event in chat_service.stream_and_persist(
            user_id=user_id,
            message=data["message"],
            language=data["language"],
            mode=data["mode"],
        ):
            yield (
                f"event: {event['event']}\n"
                f"data: {json.dumps(event['data'], ensure_ascii=False)}\n\n"
            )

    response = Response(stream_with_context(generate()), mimetype="text/event-stream")
    response.headers["Cache-Control"] = "no-cache"
    response.headers["X-Accel-Buffering"] = "no"
    return response


@api_login_required
def history():
    user = current_user()
    items = chat_service.history(user["_id"], limit=50)
    return ok({"items": items, "ai_enabled": gemini_service.is_available()})


@api_login_required
def delete_one(chat_id: str):
    user = current_user()
    if not chat_service.remove(user["_id"], chat_id):
        return not_found("Chat not found")
    return ok(message="Chat deleted")


@api_login_required
def clear_history():
    user = current_user()
    deleted = chat_service.clear(user["_id"])
    return ok({"deleted": deleted}, message="History cleared")


def status():
    return ok({"ai_enabled": gemini_service.is_available()})
