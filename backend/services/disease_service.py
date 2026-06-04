"""Disease CRUD service layer."""
from typing import Any, Dict, List, Optional

from backend.models import disease as disease_model
from backend.utils.format import serialize, serialize_many


def list_all() -> List[Dict[str, Any]]:
    return serialize_many(disease_model.list_all())


def get(disease_id: Any) -> Optional[Dict[str, Any]]:
    return serialize(disease_model.find_by_id(disease_id))


def create(data: Dict[str, Any]) -> Dict[str, Any]:
    return serialize(disease_model.create(data)) or {}


def update(disease_id: Any, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    return serialize(disease_model.update(disease_id, data))


def remove(disease_id: Any) -> bool:
    return disease_model.delete(disease_id)
