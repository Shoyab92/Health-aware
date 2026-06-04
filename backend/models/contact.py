"""Contact-message model."""
from typing import Any, Dict, List

from backend.config.database import Database
from backend.utils.format import now_utc, to_object_id


COLLECTION = "contacts"


def _coll():
    return Database.get()[COLLECTION]


def create(name: str, email: str, message: str) -> Dict[str, Any]:
    doc = {
        "name": name,
        "email": email,
        "message": message,
        "created_at": now_utc(),
    }
    result = _coll().insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc


def list_all(limit: int = 100) -> List[Dict[str, Any]]:
    return list(_coll().find().sort("created_at", -1).limit(limit))


def delete(contact_id: Any) -> bool:
    oid = to_object_id(contact_id)
    if oid is None:
        return False
    return _coll().delete_one({"_id": oid}).deleted_count > 0


def count() -> int:
    return _coll().count_documents({})
