"""Input validation helpers used by controllers."""
from typing import Any, Dict, List, Tuple

from email_validator import EmailNotValidError, validate_email


class ValidationError(Exception):
    def __init__(self, errors: Dict[str, str]):
        super().__init__("Validation failed")
        self.errors = errors


def require_fields(payload: Any, fields: List[str]) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError({"_": "Request body must be a JSON object."})
    missing = {f: "This field is required." for f in fields if not str(payload.get(f, "")).strip()}
    if missing:
        raise ValidationError(missing)
    return {f: payload[f] for f in fields}


def normalise_email(raw: str) -> str:
    try:
        result = validate_email(raw, check_deliverability=False)
        return result.normalized.lower()
    except EmailNotValidError as exc:
        raise ValidationError({"email": str(exc)})


def validate_password(raw: str) -> str:
    if not isinstance(raw, str) or len(raw) < 4:
        raise ValidationError({"password": "Password must be at least 4 characters."})
    if len(raw) > 128:
        raise ValidationError({"password": "Password must be 128 characters or fewer."})
    return raw


def validate_name(raw: str) -> str:
    raw = (raw or "").strip()
    if len(raw) < 2:
        raise ValidationError({"name": "Name must be at least 2 characters."})
    if len(raw) > 80:
        raise ValidationError({"name": "Name must be 80 characters or fewer."})
    return raw


def validate_signup(payload: Any) -> Tuple[str, str, str]:
    data = require_fields(payload, ["name", "email", "password"])
    return (
        validate_name(data["name"]),
        normalise_email(data["email"]),
        validate_password(data["password"]),
    )


def validate_login(payload: Any) -> Tuple[str, str]:
    data = require_fields(payload, ["email", "password"])
    return normalise_email(data["email"]), data["password"]


def validate_disease(payload: Any) -> Dict[str, Any]:
    data = require_fields(payload, ["name", "symptoms", "meaning", "tips", "risk"])
    risk = str(data["risk"]).strip().capitalize()
    if risk not in ("Low", "Medium", "High"):
        raise ValidationError({"risk": "Risk must be Low, Medium, or High."})
    p = payload or {}
    raw_specs = p.get("specialties", [])
    if isinstance(raw_specs, str):
        specialties = [s.strip() for s in raw_specs.split(",") if s.strip()]
    elif isinstance(raw_specs, list):
        specialties = [str(s).strip() for s in raw_specs if str(s).strip()]
    else:
        specialties = []
    return {
        "name": str(data["name"]).strip(),
        "symptoms": str(data["symptoms"]).strip(),
        "meaning": str(data["meaning"]).strip(),
        "tips": str(data["tips"]).strip(),
        "risk": risk,
        "category": str(p.get("category", "")).strip(),
        "specialties": specialties,
    }


def validate_contact(payload: Any) -> Dict[str, Any]:
    data = require_fields(payload, ["name", "email", "message"])
    msg = str(data["message"]).strip()
    if len(msg) < 5:
        raise ValidationError({"message": "Message must be at least 5 characters."})
    if len(msg) > 4000:
        raise ValidationError({"message": "Message is too long (max 4000 chars)."})
    return {
        "name": validate_name(data["name"]),
        "email": normalise_email(data["email"]),
        "message": msg,
    }


def validate_doctor(payload: Any) -> Dict[str, Any]:
    data = require_fields(payload, ["name", "specialty", "city"])
    p = payload or {}
    rating = p.get("rating", 0) or 0
    exp = p.get("experience_years", 0) or 0
    fee = p.get("consultation_fee", 0) or 0
    try:
        rating = max(0.0, min(5.0, float(rating)))
    except (TypeError, ValueError):
        rating = 0.0
    try:
        exp = max(0, int(exp))
    except (TypeError, ValueError):
        exp = 0
    try:
        fee = max(0, int(fee))
    except (TypeError, ValueError):
        fee = 0
    loc_raw = p.get("location") or {}
    location = None
    if isinstance(loc_raw, dict) and "lat" in loc_raw and "lng" in loc_raw:
        try:
            location = {"lat": float(loc_raw["lat"]), "lng": float(loc_raw["lng"])}
        except (TypeError, ValueError):
            location = None
    out: Dict[str, Any] = {
        "name": str(data["name"]).strip(),
        "specialty": str(data["specialty"]).strip(),
        "city": str(data["city"]).strip(),
        "qualification": str(p.get("qualification", "")).strip(),
        "hospital": str(p.get("hospital", "")).strip(),
        "address": str(p.get("address", "")).strip(),
        "phone": str(p.get("phone", "")).strip(),
        "email": str(p.get("email", "")).strip(),
        "availability": str(p.get("availability", "Mon-Sat 10:00 AM - 6:00 PM")).strip(),
        "languages": [str(x).strip() for x in (p.get("languages") or []) if str(x).strip()],
        "rating": rating,
        "experience_years": exp,
        "consultation_fee": fee,
        "image": str(p.get("image", "")).strip(),
        "bio": str(p.get("bio", "")).strip(),
    }
    if location is not None:
        out["location"] = location
    return out


def validate_chat(payload: Any) -> Dict[str, Any]:
    data = require_fields(payload, ["message"])
    msg = str(data["message"]).strip()
    if len(msg) > 2000:
        raise ValidationError({"message": "Message is too long (max 2000 chars)."})
    lang = str(payload.get("language", "en")).lower()
    if lang not in ("en", "hi", "kn"):
        lang = "en"
    mode = str(payload.get("mode", "ai")).lower()
    if mode not in ("ai", "rule"):
        mode = "ai"
    return {"message": msg, "language": lang, "mode": mode}
