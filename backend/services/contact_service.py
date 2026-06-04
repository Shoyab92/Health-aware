"""Contact-message service layer."""
from typing import Any, Dict, List

from backend.models import contact as contact_model
from backend.utils.format import serialize, serialize_many


def submit(name: str, email: str, message: str) -> Dict[str, Any]:
    return serialize(contact_model.create(name=name, email=email, message=message)) or {}


def list_all(limit: int = 100) -> List[Dict[str, Any]]:
    return serialize_many(contact_model.list_all(limit=limit))


def remove(contact_id: Any) -> bool:
    return contact_model.delete(contact_id)
