"""Admin overview / stats."""
from typing import Any, Dict, List

from backend.models import chat as chat_model
from backend.models import contact as contact_model
from backend.models import disease as disease_model
from backend.models import user as user_model
from backend.utils.format import serialize_many


def stats() -> Dict[str, int]:
    return {
        "users": user_model.count(),
        "diseases": disease_model.count(),
        "chats": chat_model.count(),
        "contacts": contact_model.count(),
    }


def users() -> List[Dict[str, Any]]:
    return serialize_many(user_model.list_all(), drop=["password"])
