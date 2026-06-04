"""Document and timestamp formatting helpers."""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from bson import ObjectId


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def to_object_id(value: Any) -> Optional[ObjectId]:
    if isinstance(value, ObjectId):
        return value
    if isinstance(value, str) and ObjectId.is_valid(value):
        return ObjectId(value)
    return None


def serialize(doc: Optional[Dict[str, Any]], drop: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
    """Convert a Mongo doc to a JSON-friendly dict."""
    if doc is None:
        return None
    drop = drop or []
    out: Dict[str, Any] = {}
    for k, v in doc.items():
        if k in drop:
            continue
        if k == "_id":
            out["id"] = str(v)
        elif isinstance(v, ObjectId):
            out[k] = str(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        else:
            out[k] = v
    return out


def serialize_many(docs, drop: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    return [serialize(d, drop) for d in docs if d is not None]
