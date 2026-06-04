"""Doctor directory model — store doctor profiles, locations, specialties."""
from typing import Any, Dict, List, Optional

from backend.config.database import Database
from backend.utils.format import now_utc, to_object_id


COLLECTION = "doctors"


def _coll():
    return Database.get()[COLLECTION]


def list_all(
    specialty: Optional[str] = None,
    city: Optional[str] = None,
    min_rating: Optional[float] = None,
    search: Optional[str] = None,
    sort: str = "rating",
    limit: int = 200,
) -> List[Dict[str, Any]]:
    q: Dict[str, Any] = {}
    if specialty:
        q["specialty"] = specialty
    if city:
        q["city"] = {"$regex": f"^{city}$", "$options": "i"}
    if min_rating is not None:
        q["rating"] = {"$gte": float(min_rating)}
    if search:
        q["$or"] = [
            {"name":       {"$regex": search, "$options": "i"}},
            {"specialty":  {"$regex": search, "$options": "i"}},
            {"hospital":   {"$regex": search, "$options": "i"}},
            {"city":       {"$regex": search, "$options": "i"}},
        ]

    sort_field = {
        "rating":     ("rating", -1),
        "experience": ("experience_years", -1),
        "fee_low":    ("consultation_fee", 1),
        "name":       ("name", 1),
    }.get(sort, ("rating", -1))

    return list(_coll().find(q).sort(*sort_field).limit(limit))


def find_by_id(doctor_id: Any) -> Optional[Dict[str, Any]]:
    oid = to_object_id(doctor_id)
    if oid is None:
        return None
    return _coll().find_one({"_id": oid})


def create(data: Dict[str, Any]) -> Dict[str, Any]:
    now = now_utc()
    doc = {**data, "created_at": now, "updated_at": now}
    result = _coll().insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc


def update(doctor_id: Any, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    oid = to_object_id(doctor_id)
    if oid is None:
        return None
    payload = {**data, "updated_at": now_utc()}
    _coll().update_one({"_id": oid}, {"$set": payload})
    return _coll().find_one({"_id": oid})


def delete(doctor_id: Any) -> bool:
    oid = to_object_id(doctor_id)
    if oid is None:
        return False
    return _coll().delete_one({"_id": oid}).deleted_count > 0


def count() -> int:
    return _coll().count_documents({})


def bulk_insert(docs: List[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    now = now_utc()
    enriched = [{**d, "created_at": now, "updated_at": now} for d in docs]
    return len(_coll().insert_many(enriched).inserted_ids)


def distinct_cities() -> List[str]:
    return sorted([c for c in _coll().distinct("city") if c])


def distinct_specialties() -> List[str]:
    return sorted([s for s in _coll().distinct("specialty") if s])


def count_by_specialty() -> List[Dict[str, Any]]:
    pipeline = [
        {"$group": {"_id": "$specialty", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    return [{"specialty": d["_id"], "count": d["count"]} for d in _coll().aggregate(pipeline)]


def count_by_city(top: int = 8) -> List[Dict[str, Any]]:
    pipeline = [
        {"$group": {"_id": "$city", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": top},
    ]
    return [{"city": d["_id"], "count": d["count"]} for d in _coll().aggregate(pipeline)]
