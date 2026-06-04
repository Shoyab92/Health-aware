"""Ensures the configured admin account exists."""
from backend.config.settings import Settings
from backend.models import user as user_model
from backend.utils.logger import get_logger


log = get_logger(__name__)


def seed_admin_user(settings: Settings) -> None:
    if not settings.ADMIN_EMAIL or not settings.ADMIN_PASSWORD:
        return
    user_model.upsert_admin(
        name=settings.ADMIN_NAME,
        email=settings.ADMIN_EMAIL.lower(),
        password=settings.ADMIN_PASSWORD,
    )
    log.info("Admin account ready (%s).", settings.ADMIN_EMAIL)
