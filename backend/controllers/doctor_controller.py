"""Doctor directory API handlers."""
from flask import request

from backend.middleware.auth import api_admin_required
from backend.services import doctor_service
from backend.utils.responses import created, not_found, ok
from backend.utils.validators import validate_doctor


def _parse_float(name: str):
    raw = request.args.get(name)
    if raw is None or raw == "":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def list_all():
    items = doctor_service.search(
        specialty=request.args.get("specialty") or None,
        city=request.args.get("city") or None,
        min_rating=_parse_float("min_rating"),
        query=request.args.get("q") or None,
        sort=request.args.get("sort", "rating"),
        lat=_parse_float("lat"),
        lng=_parse_float("lng"),
        max_km=_parse_float("max_km"),
        limit=int(request.args.get("limit", 60)),
    )
    return ok({
        "items": items,
        "specialties": doctor_service.specialties(),
        "cities": doctor_service.cities(),
    })


def get_one(doctor_id: str):
    item = doctor_service.get(doctor_id)
    if not item:
        return not_found("Doctor not found")
    return ok(item)


def recommend():
    """Either ?disease_id=... or JSON body { "symptoms": "..." }."""
    disease_id = request.args.get("disease_id")
    if disease_id:
        return ok(doctor_service.recommend_for_disease(disease_id))
    payload = request.get_json(silent=True) or {}
    text = (payload.get("symptoms") or payload.get("message") or request.args.get("q") or "").strip()
    return ok(doctor_service.recommend_for_symptoms(text))


@api_admin_required
def create():
    data = validate_doctor(request.get_json(silent=True))
    return created(doctor_service.create(data), message="Doctor added")


@api_admin_required
def update(doctor_id: str):
    data = validate_doctor(request.get_json(silent=True))
    updated = doctor_service.update(doctor_id, data)
    if not updated:
        return not_found("Doctor not found")
    return ok(updated, message="Doctor updated")


@api_admin_required
def delete(doctor_id: str):
    if not doctor_service.remove(doctor_id):
        return not_found("Doctor not found")
    return ok(message="Doctor deleted")
