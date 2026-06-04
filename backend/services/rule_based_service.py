"""Knowledge-base-driven fallback that doesn't require an external API."""
from typing import List

from backend.models import disease as disease_model


_EMERGENCY_TERMS = (
    "chest pain",
    "breathing problem",
    "shortness of breath",
    "unconscious",
    "severe bleeding",
    "heart attack",
    "heart pain",
)

_EMERGENCY_REPLY = (
    "🚨 **Emergency Alert**\n\n"
    "Your symptoms may be serious.\n"
    "**Risk Level:** 🔴 High\n\n"
    "Please contact a doctor or emergency service immediately.\n\n"
    "*Medical Disclaimer: This chatbot gives only basic health awareness. "
    "It does not replace professional medical advice.*"
)

_FALLBACK_REPLY = (
    "I could not clearly identify the issue from your message.\n\n"
    "Please describe your symptoms more clearly, for example:\n"
    "- I have fever and body pain\n"
    "- I have cough and cold\n"
    "- I have stomach pain and vomiting\n"
    "- I have headache and dizziness\n\n"
    "*Medical Disclaimer: This chatbot gives only basic health awareness. "
    "It does not replace professional medical advice.*"
)


def _split_symptoms(raw: str) -> List[str]:
    return [s.strip().lower() for s in (raw or "").split(",") if s.strip()]


def respond(message: str) -> str:
    msg = (message or "").lower().strip()
    if not msg:
        return _FALLBACK_REPLY

    for term in _EMERGENCY_TERMS:
        if term in msg:
            return _EMERGENCY_REPLY

    matches = []
    for disease in disease_model.list_all():
        symptoms = _split_symptoms(disease.get("symptoms", ""))
        if not symptoms:
            continue
        found = [s for s in symptoms if s in msg]
        if found:
            score = int((len(found) / len(symptoms)) * 100)
            matches.append({
                "name": disease.get("name", "Unknown"),
                "meaning": disease.get("meaning", ""),
                "tips": disease.get("tips", ""),
                "risk": disease.get("risk", "Low"),
                "found": found,
                "score": score,
            })

    if not matches:
        return _FALLBACK_REPLY

    matches.sort(key=lambda x: x["score"], reverse=True)
    top = matches[:3]
    lines = ["🩺 **Symptom Analysis**", ""]
    for idx, item in enumerate(top, 1):
        lines.append(f"**{idx}. Possible Issue:** {item['name']}")
        lines.append(f"**Confidence:** {item['score']}% match")
        lines.append(f"**Risk Level:** {item['risk']}")
        lines.append(f"**Matched Symptoms:** {', '.join(item['found'])}")
        if item["meaning"]:
            lines.append("")
            lines.append(f"**Meaning:** {item['meaning']}")
        if item["tips"]:
            lines.append("")
            lines.append("**Recovery Tips:**")
            for tip in item["tips"].split("|"):
                tip = tip.strip()
                if tip:
                    lines.append(f"- {tip}")
        lines.append("")
        lines.append("---")
        lines.append("")
    lines.append(
        "*Medical Disclaimer: This chatbot gives only basic health awareness "
        "and is not a final diagnosis. Please consult a doctor for proper treatment.*"
    )
    return "\n".join(lines)
