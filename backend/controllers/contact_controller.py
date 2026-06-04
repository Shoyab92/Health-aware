"""Contact API handlers."""
from flask import request

from backend.middleware.auth import api_admin_required
from backend.services import contact_service
from backend.utils.responses import created, not_found, ok
from backend.utils.validators import validate_contact


def submit():
    data = validate_contact(request.get_json(silent=True))
    return created(
        contact_service.submit(name=data["name"], email=data["email"], message=data["message"]),
        message="Message sent successfully!",
    )


@api_admin_required
def list_all():
    return ok({"items": contact_service.list_all()})


@api_admin_required
def delete(contact_id: str):
    if not contact_service.remove(contact_id):
        return not_found("Message not found")
    return ok(message="Message deleted")
