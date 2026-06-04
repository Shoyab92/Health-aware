"""Authentication business logic — built on top of the user model + JWT helper."""
from typing import Any, Dict, Tuple

from flask import current_app

from backend.models import user as user_model
from backend.utils.jwt_helper import issue_token


class AuthError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def _settings():
    return current_app.config["SETTINGS"]


def _public(user: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(user["_id"]),
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "role": user.get("role", "user"),
    }


def signup(name: str, email: str, password: str) -> Tuple[Dict[str, Any], str]:
    if user_model.find_by_email(email):
        raise AuthError("An account with this email already exists.", status=409)
    user = user_model.create(name=name, email=email, password=password, role="user")
    return _public(user), _issue_for(user)


def login(email: str, password: str) -> Tuple[Dict[str, Any], str]:
    user = user_model.find_by_email(email)
    if not user or not user_model.check_password(password, user.get("password", "")):
        raise AuthError("Invalid email or password.", status=401)
    return _public(user), _issue_for(user)


def _issue_for(user: Dict[str, Any]) -> str:
    settings = _settings()
    return issue_token(
        secret=settings.JWT_SECRET,
        payload={
            "sub": str(user["_id"]),
            "email": user.get("email", ""),
            "role": user.get("role", "user"),
        },
        expires_hours=settings.JWT_EXPIRES_HOURS,
    )


def public_profile(user: Dict[str, Any]) -> Dict[str, Any]:
    return _public(user)
