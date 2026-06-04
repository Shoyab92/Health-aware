"""Centralised, type-safe configuration loaded from environment."""
import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv


load_dotenv()


def _env(key: str, default: str = "") -> str:
    return os.getenv(key, default).strip()


def _env_int(key: str, default: int) -> int:
    raw = _env(key)
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


def _env_list(key: str, default: List[str]) -> List[str]:
    raw = _env(key)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    FLASK_ENV: str
    DEBUG: bool
    SECRET_KEY: str
    HOST: str
    PORT: int

    MONGO_URI: str
    MONGO_DB: str

    JWT_SECRET: str
    JWT_EXPIRES_HOURS: int

    ADMIN_NAME: str
    ADMIN_EMAIL: str
    ADMIN_PASSWORD: str

    GEMINI_API_KEY: str
    GEMINI_MODEL: str

    CORS_ORIGINS: List[str]

    @classmethod
    def load(cls) -> "Settings":
        return cls(
            FLASK_ENV=_env("FLASK_ENV", "development"),
            DEBUG=_env("FLASK_DEBUG", "1") in ("1", "true", "True"),
            SECRET_KEY=_env("SECRET_KEY", "healthaware-dev-secret"),
            HOST=_env("HOST", "127.0.0.1"),
            PORT=_env_int("PORT", 5000),
            MONGO_URI=_env("MONGO_URI", "mongodb://127.0.0.1:27017"),
            MONGO_DB=_env("MONGO_DB", "healthaware"),
            JWT_SECRET=_env("JWT_SECRET", "healthaware-jwt-dev-secret"),
            JWT_EXPIRES_HOURS=_env_int("JWT_EXPIRES_HOURS", 24),
            ADMIN_NAME=_env("ADMIN_NAME", "Administrator"),
            ADMIN_EMAIL=_env("ADMIN_EMAIL", "admin@gmail.com"),
            ADMIN_PASSWORD=_env("ADMIN_PASSWORD", "admin123"),
            GEMINI_API_KEY=_env("GEMINI_API_KEY"),
            GEMINI_MODEL=_env("GEMINI_MODEL", "gemini-3.1-flash-lite"),
            CORS_ORIGINS=_env_list("CORS_ORIGINS", ["*"]),
        )
