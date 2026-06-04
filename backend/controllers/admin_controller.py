"""Admin overview API handlers."""
from backend.middleware.auth import api_admin_required
from backend.services import admin_service, chat_service
from backend.utils.responses import ok


@api_admin_required
def stats():
    return ok(admin_service.stats())


@api_admin_required
def users():
    return ok({"items": admin_service.users()})


@api_admin_required
def recent_chats():
    return ok({"items": chat_service.recent_for_admin(limit=50)})
