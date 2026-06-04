"""Optional translation via deep-translator. Fails gracefully if unavailable."""
from typing import Optional

from backend.utils.logger import get_logger


log = get_logger(__name__)

try:  # pragma: no cover - optional import
    from deep_translator import GoogleTranslator  # type: ignore
except Exception:  # noqa: BLE001
    GoogleTranslator = None  # type: ignore


_LANG_MAP = {"hi": "hi", "kn": "kn"}


def translate(text: str, target_lang: str) -> str:
    if not text or target_lang == "en":
        return text
    target = _LANG_MAP.get(target_lang)
    if not target:
        return text
    if GoogleTranslator is None:
        return text
    try:
        return GoogleTranslator(source="auto", target=target).translate(text)
    except Exception as exc:  # noqa: BLE001
        log.warning("Translation failed (%s): %s", target_lang, exc)
        return text
