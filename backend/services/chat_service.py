"""Chat orchestration: pick AI vs rule-based, translate, persist."""
from typing import Any, Dict, Generator, List

from backend.models import chat as chat_model
from backend.services import gemini_service, rule_based_service
from backend.services.translation_service import translate
from backend.utils.format import serialize, serialize_many


def _generate(message: str, mode: str) -> str:
    if mode == "rule":
        return rule_based_service.respond(message)
    return gemini_service.generate(message)


def ask(user_id: Any, message: str, language: str, mode: str) -> Dict[str, Any]:
    reply_raw = _generate(message, mode)
    reply = translate(reply_raw, language)
    record = chat_model.create(user_id, message, reply, language=language, mode=mode)
    return {
        "id": str(record["_id"]),
        "user_msg": message,
        "bot_msg": reply,
        "language": language,
        "mode": mode,
        "created_at": record["created_at"].isoformat(),
        "ai_enabled": gemini_service.is_available() and mode == "ai",
    }


def stream_and_persist(
    user_id: Any, message: str, language: str, mode: str
) -> Generator[Dict[str, Any], None, None]:
    """Yield events: {'event': 'chunk'|'done'|'error', 'data': ...}.

    Translation is deferred to the end so we don't translate every chunk.
    Final reply is then saved to MongoDB.
    """
    parts: List[str] = []
    try:
        if mode == "rule":
            full = rule_based_service.respond(message)
            full = translate(full, language)
            yield {"event": "chunk", "data": full}
            record = chat_model.create(user_id, message, full, language=language, mode=mode)
            yield {
                "event": "done",
                "data": {"id": str(record["_id"]), "reply": full},
            }
            return

        for chunk in gemini_service.stream(message):
            parts.append(chunk)
            yield {"event": "chunk", "data": chunk}

        full = "".join(parts).strip()
        if language != "en" and full:
            translated = translate(full, language)
            if translated and translated != full:
                full = translated
                yield {"event": "translated", "data": full}
        record = chat_model.create(user_id, message, full, language=language, mode=mode)
        yield {"event": "done", "data": {"id": str(record["_id"]), "reply": full}}
    except Exception as exc:  # noqa: BLE001
        yield {"event": "error", "data": str(exc)}


def history(user_id: Any, limit: int = 30) -> List[Dict[str, Any]]:
    docs = chat_model.list_for_user(user_id, limit=limit)
    return serialize_many(docs)


def recent_for_admin(limit: int = 50) -> List[Dict[str, Any]]:
    return serialize_many(chat_model.list_recent(limit=limit))


def remove(user_id: Any, chat_id: Any) -> bool:
    return chat_model.delete_one(user_id, chat_id)


def clear(user_id: Any) -> int:
    return chat_model.clear_for_user(user_id)


def detail(record: Dict[str, Any]) -> Dict[str, Any]:
    return serialize(record) or {}
