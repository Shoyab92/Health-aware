"""Google Gemini integration with streaming + safety + graceful fallback.

Uses the official `google-genai` SDK (the unified client). Supports any
Gemini model the API exposes — including `gemini-3.1-flash-lite`.
"""
from typing import Generator, Optional

from flask import current_app

from backend.services import rule_based_service
from backend.utils.logger import get_logger


log = get_logger(__name__)

try:  # pragma: no cover - optional import
    from google import genai  # type: ignore
    from google.genai import types as genai_types  # type: ignore
except Exception:  # noqa: BLE001
    genai = None  # type: ignore
    genai_types = None  # type: ignore


_SYSTEM_PROMPT = """You are HealthAware, a careful public-health awareness assistant.

Rules you MUST follow:
- You do NOT give a final medical diagnosis.
- You always recommend the user consult a qualified doctor for confirmation.
- For serious or emergency symptoms (chest pain, breathing difficulty, severe bleeding, fainting, signs of stroke), immediately advise contacting emergency services and stop offering self-care advice.
- Be concise, empathetic, evidence-based, and avoid alarming the user unnecessarily.

Respond in this Markdown structure (omit a section only if it doesn't apply):

🔍 **Possible Condition(s):** brief list, with the most likely first
⚠️ **Risk Level:** 🟢 Low / 🟡 Moderate / 🔴 High
📊 **Severity:** Mild / Moderate / Severe
💊 **Recovery & Self-care Tips:** 3-5 short, practical bullets
✨ **Personalized Insight:** one or two short sentences tailored to what the user described
🩺 **When to see a doctor:** clear, specific guidance

Always end with this disclaimer on its own line:
> ⚠️ This is health awareness only, not medical diagnosis. Please consult a qualified doctor.
"""


_client = None
_client_key = None


def _settings():
    return current_app.config["SETTINGS"]


def _api_key() -> str:
    return _settings().GEMINI_API_KEY


def _model_name() -> str:
    return _settings().GEMINI_MODEL


def _ensure_client() -> bool:
    """Lazily build a `genai.Client`. Re-builds if the API key in env changes."""
    global _client, _client_key
    if genai is None:
        return False
    key = _api_key()
    if not key:
        return False
    if _client is not None and _client_key == key:
        return True
    _client = genai.Client(api_key=key)
    _client_key = key
    log.info("Gemini configured (model=%s).", _model_name())
    return True


def _generation_config():
    """Return a GenerateContentConfig if the SDK is available, else None."""
    if genai_types is None:
        return None
    return genai_types.GenerateContentConfig(
        system_instruction=_SYSTEM_PROMPT,
        temperature=0.4,
        max_output_tokens=1500,
    )


def is_available() -> bool:
    """True if a real Gemini call can be attempted."""
    if genai is None:
        return False
    return bool(_api_key())


def generate(message: str) -> str:
    """Single-shot, non-streaming reply. Falls back to rule-based on any failure."""
    if not _ensure_client():
        return rule_based_service.respond(message)
    try:
        response = _client.models.generate_content(
            model=_model_name(),
            contents=message.strip(),
            config=_generation_config(),
        )
        text = (getattr(response, "text", "") or "").strip()
        return text or rule_based_service.respond(message)
    except Exception as exc:  # noqa: BLE001
        log.warning("Gemini generate failed: %s", exc)
        return rule_based_service.respond(message)


def stream(message: str) -> Generator[str, None, None]:
    """Yield response chunks. On failure, yields the full rule-based reply once."""
    if not _ensure_client():
        yield rule_based_service.respond(message)
        return
    try:
        response = _client.models.generate_content_stream(
            model=_model_name(),
            contents=message.strip(),
            config=_generation_config(),
        )
        emitted = False
        for chunk in response:
            piece: Optional[str] = getattr(chunk, "text", None)
            if piece:
                emitted = True
                yield piece
        if not emitted:
            yield rule_based_service.respond(message)
    except Exception as exc:  # noqa: BLE001
        log.warning("Gemini stream failed: %s", exc)
        yield rule_based_service.respond(message)
