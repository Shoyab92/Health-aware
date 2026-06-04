"""Doctor service — search, geo-ranking, and disease→specialty recommendations."""
import math
from typing import Any, Dict, List, Optional

from backend.models import disease as disease_model
from backend.models import doctor as doctor_model
from backend.utils.format import serialize, serialize_many


# Disease keyword -> primary specialties (ordered by relevance).
# Used as a fallback if a disease document doesn't carry its own `specialties` list.
DISEASE_SPECIALTY_MAP = {
    "cold":      ["General Physician", "ENT", "Pulmonologist"],
    "flu":       ["General Physician", "Pulmonologist"],
    "fever":     ["General Physician", "Internal Medicine"],
    "viral":     ["General Physician", "Internal Medicine"],
    "cough":     ["Pulmonologist", "General Physician", "ENT"],
    "throat":    ["ENT", "General Physician"],
    "headache":  ["Neurologist", "General Physician"],
    "migraine":  ["Neurologist", "General Physician"],
    "stomach":   ["Gastroenterologist", "General Physician"],
    "food":      ["Gastroenterologist", "General Physician"],
    "vomit":     ["Gastroenterologist", "General Physician"],
    "diarrh":    ["Gastroenterologist", "General Physician"],
    "diabet":    ["Endocrinologist", "Diabetologist", "General Physician"],
    "sugar":     ["Endocrinologist", "Diabetologist"],
    "blood pressure": ["Cardiologist", "General Physician"],
    "bp":        ["Cardiologist", "General Physician"],
    "hypertension": ["Cardiologist"],
    "chest":     ["Cardiologist", "Pulmonologist"],
    "asthma":    ["Pulmonologist", "Allergist"],
    "breath":    ["Pulmonologist", "Cardiologist"],
    "skin":      ["Dermatologist"],
    "rash":      ["Dermatologist", "Allergist"],
    "allergy":   ["Allergist", "Dermatologist"],
    "joint":     ["Orthopedic", "Rheumatologist"],
    "bone":      ["Orthopedic"],
    "fracture":  ["Orthopedic"],
    "eye":       ["Ophthalmologist"],
    "vision":    ["Ophthalmologist"],
    "ear":       ["ENT"],
    "dental":    ["Dentist"],
    "tooth":     ["Dentist"],
    "depress":   ["Psychiatrist", "Psychologist"],
    "anxiety":   ["Psychiatrist", "Psychologist"],
    "stress":    ["Psychologist", "Psychiatrist"],
    "pregnan":   ["Gynecologist", "Obstetrician"],
    "menstr":    ["Gynecologist"],
    "kidney":    ["Nephrologist", "Urologist"],
    "urinary":   ["Urologist"],
    "liver":     ["Hepatologist", "Gastroenterologist"],
    "child":     ["Pediatrician"],
    "infant":    ["Pediatrician"],
    "cancer":    ["Oncologist"],
    "dengue":    ["General Physician", "Infectious Disease"],
    "malaria":   ["General Physician", "Infectious Disease"],
    "covid":     ["Pulmonologist", "General Physician", "Infectious Disease"],
}


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance between two lat/lng points, in kilometers."""
    R = 6371.0088
    rlat1, rlat2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat / 2) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlng / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _attach_distance(items: List[Dict[str, Any]], lat: float, lng: float) -> List[Dict[str, Any]]:
    for it in items:
        loc = it.get("location") or {}
        if "lat" in loc and "lng" in loc:
            it["distance_km"] = round(_haversine_km(lat, lng, loc["lat"], loc["lng"]), 2)
        else:
            it["distance_km"] = None
    return items


def search(
    specialty: Optional[str] = None,
    city: Optional[str] = None,
    min_rating: Optional[float] = None,
    query: Optional[str] = None,
    sort: str = "rating",
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    max_km: Optional[float] = None,
    limit: int = 60,
) -> List[Dict[str, Any]]:
    items = serialize_many(
        doctor_model.list_all(
            specialty=specialty,
            city=city,
            min_rating=min_rating,
            search=query,
            sort=sort,
            limit=300,
        )
    )

    if lat is not None and lng is not None:
        _attach_distance(items, lat, lng)
        if max_km is not None:
            items = [d for d in items if d.get("distance_km") is not None and d["distance_km"] <= max_km]
        if sort == "distance":
            items.sort(key=lambda d: d.get("distance_km") if d.get("distance_km") is not None else 1e9)

    return items[:limit]


def get(doctor_id: Any) -> Optional[Dict[str, Any]]:
    return serialize(doctor_model.find_by_id(doctor_id))


def create(data: Dict[str, Any]) -> Dict[str, Any]:
    return serialize(doctor_model.create(data)) or {}


def update(doctor_id: Any, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    return serialize(doctor_model.update(doctor_id, data))


def remove(doctor_id: Any) -> bool:
    return doctor_model.delete(doctor_id)


def cities() -> List[str]:
    return doctor_model.distinct_cities()


def specialties() -> List[str]:
    return doctor_model.distinct_specialties()


def _specialties_for_disease(d: Dict[str, Any]) -> List[str]:
    """Pick recommended specialties for a disease document. Falls back to keyword map."""
    if d.get("specialties"):
        return [s for s in d["specialties"] if s]
    name = (d.get("name") or "").lower()
    symptoms = (d.get("symptoms") or "").lower()
    blob = f"{name} {symptoms}"
    matched: List[str] = []
    for key, specs in DISEASE_SPECIALTY_MAP.items():
        if key in blob:
            for s in specs:
                if s not in matched:
                    matched.append(s)
    return matched or ["General Physician"]


def recommend_for_disease(disease_id: Any, top: int = 8) -> Dict[str, Any]:
    d = disease_model.find_by_id(disease_id)
    if not d:
        return {"disease": None, "specialties": [], "doctors": []}
    specs = _specialties_for_disease(d)
    doctors: List[Dict[str, Any]] = []
    seen = set()
    for sp in specs:
        for raw in doctor_model.list_all(specialty=sp, limit=20):
            sid = str(raw["_id"])
            if sid in seen:
                continue
            seen.add(sid)
            doctors.append(raw)
            if len(doctors) >= top:
                break
        if len(doctors) >= top:
            break
    return {
        "disease": serialize(d),
        "specialties": specs,
        "doctors": serialize_many(doctors),
    }


def recommend_for_symptoms(text: str, top: int = 8) -> Dict[str, Any]:
    blob = (text or "").lower()
    if not blob.strip():
        return {"specialties": [], "doctors": []}
    matched: List[str] = []
    for key, specs in DISEASE_SPECIALTY_MAP.items():
        if key in blob:
            for s in specs:
                if s not in matched:
                    matched.append(s)
    if not matched:
        matched = ["General Physician"]

    doctors: List[Dict[str, Any]] = []
    seen = set()
    for sp in matched:
        for raw in doctor_model.list_all(specialty=sp, limit=20):
            sid = str(raw["_id"])
            if sid in seen:
                continue
            seen.add(sid)
            doctors.append(raw)
            if len(doctors) >= top:
                break
        if len(doctors) >= top:
            break
    return {"specialties": matched, "doctors": serialize_many(doctors)}


def specialty_counts() -> List[Dict[str, Any]]:
    return doctor_model.count_by_specialty()


def city_counts() -> List[Dict[str, Any]]:
    return doctor_model.count_by_city()
