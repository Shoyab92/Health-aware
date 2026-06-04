"""Centralised error handling — converts exceptions to consistent JSON or HTML."""
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from backend.services.auth_service import AuthError
from backend.utils.logger import get_logger
from backend.utils.validators import ValidationError


log = get_logger(__name__)


def _is_api(req) -> bool:
    return req.path.startswith("/api/") or req.is_json


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ValidationError)
    def _handle_validation(err: ValidationError):
        if _is_api(request):
            return jsonify({"success": False, "message": "Validation failed", "errors": err.errors}), 422
        return jsonify(err.errors), 422

    @app.errorhandler(AuthError)
    def _handle_auth(err: AuthError):
        return jsonify({"success": False, "message": str(err)}), err.status

    @app.errorhandler(HTTPException)
    def _handle_http(err: HTTPException):
        if _is_api(request):
            return jsonify({"success": False, "message": err.description, "code": err.code}), err.code
        return err

    @app.errorhandler(Exception)
    def _handle_unexpected(err: Exception):
        log.exception("Unhandled error: %s", err)
        if _is_api(request):
            return jsonify({"success": False, "message": "Internal server error"}), 500
        try:
            return render_template("login.html"), 500
        except Exception:  # noqa: BLE001
            return "Internal server error", 500
