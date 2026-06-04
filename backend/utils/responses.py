"""Uniform JSON response helpers."""
from typing import Any, Optional, Tuple

from flask import jsonify


def ok(data: Any = None, message: str = "OK", status: int = 200) -> Tuple[Any, int]:
    return jsonify({"success": True, "message": message, "data": data}), status


def created(data: Any = None, message: str = "Created") -> Tuple[Any, int]:
    return ok(data=data, message=message, status=201)


def fail(message: str, status: int = 400, errors: Optional[Any] = None) -> Tuple[Any, int]:
    body = {"success": False, "message": message}
    if errors is not None:
        body["errors"] = errors
    return jsonify(body), status


def unauthorized(message: str = "Authentication required") -> Tuple[Any, int]:
    return fail(message, status=401)


def forbidden(message: str = "Forbidden") -> Tuple[Any, int]:
    return fail(message, status=403)


def not_found(message: str = "Resource not found") -> Tuple[Any, int]:
    return fail(message, status=404)


def server_error(message: str = "Internal server error") -> Tuple[Any, int]:
    return fail(message, status=500)
