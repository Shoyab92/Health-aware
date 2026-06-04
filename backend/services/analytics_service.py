"""Analytics aggregations powering the dashboard charts."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from backend.config.database import Database
from backend.models import chat as chat_model
from backend.models import contact as contact_model
from backend.models import disease as disease_model
from backend.models import doctor as doctor_model
from backend.models import user as user_model


def overview() -> Dict[str, Any]:
    return {
        "users": user_model.count(),
        "doctors": doctor_model.count(),
        "diseases": disease_model.count(),
        "chats": chat_model.count(),
        "contacts": contact_model.count(),
    }


def chats_per_day(days: int = 14) -> List[Dict[str, Any]]:
    """Bucket chats into the last `days` days. Always returns a contiguous range."""
    db = Database.get()
    cutoff = datetime.now(timezone.utc) - timedelta(days=days - 1)
    cursor = db.chats.find(
        {"created_at": {"$gte": cutoff}}, projection={"created_at": 1, "mode": 1, "language": 1}
    )
    counts: Counter = Counter()
    for c in cursor:
        ts = c.get("created_at")
        if not isinstance(ts, datetime):
            continue
        key = ts.date().isoformat()
        counts[key] += 1

    out = []
    today = datetime.now(timezone.utc).date()
    for i in range(days - 1, -1, -1):
        day = today - timedelta(days=i)
        key = day.isoformat()
        out.append({"date": key, "count": counts.get(key, 0)})
    return out


def chat_mode_split() -> List[Dict[str, Any]]:
    db = Database.get()
    pipeline = [
        {"$group": {"_id": {"$ifNull": ["$mode", "ai"]}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    return [{"mode": d["_id"], "count": d["count"]} for d in db.chats.aggregate(pipeline)]


def chat_language_split() -> List[Dict[str, Any]]:
    db = Database.get()
    pipeline = [
        {"$group": {"_id": {"$ifNull": ["$language", "en"]}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    label = {"en": "English", "hi": "Hindi", "kn": "Kannada"}
    return [
        {"language": label.get(d["_id"], d["_id"]), "code": d["_id"], "count": d["count"]}
        for d in db.chats.aggregate(pipeline)
    ]


def disease_risk_split() -> List[Dict[str, Any]]:
    db = Database.get()
    pipeline = [
        {"$group": {"_id": "$risk", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    return [{"risk": d["_id"] or "Unknown", "count": d["count"]} for d in db.diseases.aggregate(pipeline)]


def trending_symptoms(top: int = 8) -> List[Dict[str, Any]]:
    """Rough keyword frequency across user messages — quick health-trend signal."""
    db = Database.get()
    cursor = db.chats.find({}, projection={"user_msg": 1}).limit(1000)
    keywords = [
        "fever", "cough", "cold", "headache", "stomach", "pain", "vomit",
        "diabetes", "sugar", "pressure", "asthma", "breath", "throat",
        "skin", "rash", "joint", "back", "anxiety", "stress", "dengue",
    ]
    counts: Counter = Counter()
    for c in cursor:
        msg = (c.get("user_msg") or "").lower()
        for kw in keywords:
            if kw in msg:
                counts[kw] += 1
    return [{"keyword": k, "count": v} for k, v in counts.most_common(top)]


def doctors_by_specialty() -> List[Dict[str, Any]]:
    return doctor_model.count_by_specialty()


def doctors_by_city() -> List[Dict[str, Any]]:
    return doctor_model.count_by_city()


def dashboard() -> Dict[str, Any]:
    return {
        "overview": overview(),
        "chats_per_day": chats_per_day(),
        "chat_mode_split": chat_mode_split(),
        "chat_language_split": chat_language_split(),
        "disease_risk_split": disease_risk_split(),
        "trending_symptoms": trending_symptoms(),
        "doctors_by_specialty": doctors_by_specialty(),
        "doctors_by_city": doctors_by_city(),
    }
