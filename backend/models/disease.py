"""Disease knowledge-base model."""
from typing import Any, Dict, List, Optional

from backend.config.database import Database
from backend.utils.format import now_utc, to_object_id


COLLECTION = "diseases"


def _coll():
    return Database.get()[COLLECTION]


def list_all() -> List[Dict[str, Any]]:
    return list(_coll().find().sort("name", 1))


def find_by_id(disease_id: Any) -> Optional[Dict[str, Any]]:
    oid = to_object_id(disease_id)
    if oid is None:
        return None
    return _coll().find_one({"_id": oid})


def create(data: Dict[str, Any]) -> Dict[str, Any]:
    now = now_utc()
    doc = {**data, "created_at": now, "updated_at": now}
    result = _coll().insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc


def update(disease_id: Any, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    oid = to_object_id(disease_id)
    if oid is None:
        return None
    payload = {**data, "updated_at": now_utc()}
    _coll().update_one({"_id": oid}, {"$set": payload})
    return _coll().find_one({"_id": oid})


def delete(disease_id: Any) -> bool:
    oid = to_object_id(disease_id)
    if oid is None:
        return False
    result = _coll().delete_one({"_id": oid})
    return result.deleted_count > 0


def count() -> int:
    return _coll().count_documents({})


def bulk_insert(docs: List[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    now = now_utc()
    enriched = [{**d, "created_at": now, "updated_at": now} for d in docs]
    result = _coll().insert_many(enriched)
    return len(result.inserted_ids)
