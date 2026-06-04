"""JWT issue/verify helpers."""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt


class TokenError(Exception):
    pass


def issue_token(secret: str, payload: Dict[str, Any], expires_hours: int) -> str:
    now = datetime.now(timezone.utc)
    body = {
        **payload,
        "iat": now,
        "exp": now + timedelta(hours=expires_hours),
    }
    return jwt.encode(body, secret, algorithm="HS256")


def verify_token(secret: str, token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError as exc:
        raise TokenError("Session expired. Please log in again.") from exc
    except jwt.InvalidTokenError as exc:
        raise TokenError("Invalid authentication token.") from exc


def extract_bearer(auth_header: Optional[str]) -> Optional[str]:
    if not auth_header:
        return None
    parts = auth_header.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    return parts[1].strip() or None
