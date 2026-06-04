"""Chat history model."""
from typing import Any, Dict, List, Optional

from bson import ObjectId

from backend.config.database import Database
from backend.utils.format import now_utc, to_object_id


COLLECTION = "chats"


def _coll():
    return Database.get()[COLLECTION]


def create(user_id: Any, user_msg: str, bot_msg: str, language: str, mode: str) -> Dict[str, Any]:
    oid = to_object_id(user_id)
    doc = {
        "user_id": oid,
        "user_msg": user_msg,
        "bot_msg": bot_msg,
        "language": language,
        "mode": mode,
        "created_at": now_utc(),
    }
    result = _coll().insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc


def list_for_user(user_id: Any, limit: int = 30) -> List[Dict[str, Any]]:
    oid = to_object_id(user_id)
    if oid is None:
        return []
    return list(_coll().find({"user_id": oid}).sort("created_at", -1).limit(limit))


def list_recent(limit: int = 50) -> List[Dict[str, Any]]:
    return list(_coll().find().sort("created_at", -1).limit(limit))


def delete_one(user_id: Any, chat_id: Any) -> bool:
    user_oid = to_object_id(user_id)
    chat_oid = to_object_id(chat_id)
    if user_oid is None or chat_oid is None:
        return False
    result = _coll().delete_one({"_id": chat_oid, "user_id": user_oid})
    return result.deleted_count > 0


def clear_for_user(user_id: Any) -> int:
    oid = to_object_id(user_id)
    if oid is None:
        return 0
    result = _coll().delete_many({"user_id": oid})
    return result.deleted_count


def count() -> int:
    return _coll().count_documents({})
