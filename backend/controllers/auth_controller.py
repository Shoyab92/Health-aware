"""Auth API handlers."""
from flask import g, request, session

from backend.middleware.auth import api_login_required, current_user
from backend.services import auth_service
from backend.utils.responses import created, fail, ok
from backend.utils.validators import validate_login, validate_signup


def signup():
    name, email, password = validate_signup(request.get_json(silent=True))
    user, token = auth_service.signup(name, email, password)
    session["user_id"] = user["id"]
    session["jwt"] = token
    return created({"user": user, "token": token}, message="Account created")


def login():
    email, password = validate_login(request.get_json(silent=True))
    user, token = auth_service.login(email, password)
    session["user_id"] = user["id"]
    session["jwt"] = token
    return ok({"user": user, "token": token}, message="Logged in")


def logout():
    session.clear()
    return ok(message="Logged out")


@api_login_required
def me():
    user = current_user()
    if not user:
        return fail("Not authenticated", status=401)
    return ok({"user": auth_service.public_profile(user)})
