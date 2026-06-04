"""Disease CRUD API handlers."""
from flask import request

from backend.middleware.auth import api_admin_required
from backend.services import disease_service
from backend.utils.responses import created, not_found, ok
from backend.utils.validators import validate_disease


def list_all():
    return ok({"items": disease_service.list_all()})


def get_one(disease_id: str):
    item = disease_service.get(disease_id)
    if not item:
        return not_found("Disease not found")
    return ok(item)


@api_admin_required
def create():
    data = validate_disease(request.get_json(silent=True))
    return created(disease_service.create(data), message="Disease added")


@api_admin_required
def update(disease_id: str):
    data = validate_disease(request.get_json(silent=True))
    updated = disease_service.update(disease_id, data)
    if not updated:
        return not_found("Disease not found")
    return ok(updated, message="Disease updated")


@api_admin_required
def delete(disease_id: str):
    if not disease_service.remove(disease_id):
        return not_found("Disease not found")
    return ok(message="Disease deleted")
