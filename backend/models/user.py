"""User model — handles persistence for the `users` collection."""
from typing import Any, Dict, List, Optional

import bcrypt
from bson import ObjectId

from backend.config.database import Database
from backend.utils.format import now_utc, to_object_id


COLLECTION = "users"


def _coll():
    return Database.get()[COLLECTION]


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create(name: str, email: str, password: str, role: str = "user") -> Dict[str, Any]:
    doc = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": role,
        "created_at": now_utc(),
        "updated_at": now_utc(),
    }
    result = _coll().insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc


def find_by_email(email: str) -> Optional[Dict[str, Any]]:
    return _coll().find_one({"email": email.lower()})


def find_by_id(user_id: Any) -> Optional[Dict[str, Any]]:
    oid = to_object_id(user_id)
    if oid is None:
        return None
    return _coll().find_one({"_id": oid})


def list_all(limit: int = 200) -> List[Dict[str, Any]]:
    return list(_coll().find({}, {"password": 0}).sort("created_at", -1).limit(limit))


def upsert_admin(name: str, email: str, password: str) -> Dict[str, Any]:
    """Used by the seeder to ensure the configured admin always exists."""
    existing = find_by_email(email)
    now = now_utc()
    if existing:
        _coll().update_one(
            {"_id": existing["_id"]},
            {"$set": {"role": "admin", "name": name, "updated_at": now}},
        )
        return _coll().find_one({"_id": existing["_id"]})
    return create(name=name, email=email, password=password, role="admin")


def count() -> int:
    return _coll().count_documents({})
