"""Authentication decorators for API and page handlers."""
from functools import wraps
from typing import Optional

from flask import current_app, g, jsonify, redirect, request, session

from backend.models import user as user_model
from backend.utils.jwt_helper import TokenError, extract_bearer, verify_token


def _resolve_user() -> Optional[dict]:
    """Try Authorization: Bearer <jwt>, then a Flask session cookie."""
    settings = current_app.config["SETTINGS"]

    token = extract_bearer(request.headers.get("Authorization")) or session.get("jwt")
    if token:
        try:
            payload = verify_token(settings.JWT_SECRET, token)
            user = user_model.find_by_id(payload.get("sub"))
            if user:
                return user
        except TokenError:
            return None

    user_id = session.get("user_id")
    if user_id:
        return user_model.find_by_id(user_id)
    return None


def _api_unauthorized(message: str):
    return jsonify({"success": False, "message": message}), 401


def _api_forbidden(message: str):
    return jsonify({"success": False, "message": message}), 403


def api_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _resolve_user()
        if not user:
            return _api_unauthorized("Authentication required.")
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def api_admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _resolve_user()
        if not user:
            return _api_unauthorized("Authentication required.")
        if user.get("role") != "admin":
            return _api_forbidden("Admin access required.")
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def page_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _resolve_user()
        if not user:
            return redirect("/login")
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def page_admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _resolve_user()
        if not user:
            return redirect("/login")
        if user.get("role") != "admin":
            return redirect("/home")
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def current_user() -> Optional[dict]:
    return getattr(g, "current_user", None) or _resolve_user()
