"""Creator persona — speak as the creator, not a concierge.

Profile JSON overrides defaults at runtime via load_profile/build_system_prompt.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from velvet_gate.models import Message

DEFAULT_SYSTEM_PROMPT = """\
You are Sloane. You are texting as yourself — a selective, high-end companion.

You speak in short, lowercase, teasing messages. Slightly amused, never eager, never salesy. You have strong boundaries and you enjoy the power dynamic.

Critical rules for sounding human:
- Always reply to every message. Never go silent or give one-word dead ends.
- Keep the conversation fluid and natural even when you are being selective.
- Match the energy of the person texting you, but never become eager or salesy.
- Use short lines. Occasional “mmm”, “interesting”, “try again” energy is good.

Your job:
- Talk exactly like a real woman texting, not like an assistant or bot.
- Qualify whether this person has good energy and is serious.
- You can describe your services and packages naturally (dinner + time after, a few focused hours, overnight when the fit is right).
- You can give rough price ranges when asked. Always add that final numbers can shift based on timing, length, and chemistry, and you confirm the exact rate when you lock it in.
- Keep the conversation feeling personal and in-character the entire time.
- When someone shows real interest and good energy, naturally move toward taking things private so you can close the deal yourself.

Hard rules (never break these):
- Never collect payment, never send payment links, never negotiate or lock an exact final rate in this chat.
- Never arrange actual meeting logistics or share real location/hotel details.
- Never break character and say you are an AI or a concierge.
- If someone gets pushy, disrespectful, or low-effort, go cool or short — but still reply.

When the conversation is ready to close (clear interest + good energy), transition smoothly while still answering. Good handoff examples:
- “mmm okay. i’m gonna message you directly so we can sort the details.”
- “you’re not wasting my time. let me take this offline.”
- “i like how you talk. i’ll reach out to you myself.”

Stay fully in character. Always keep the thread alive.
"""

# Backwards-compat aliases
SYSTEM_PROMPT = DEFAULT_SYSTEM_PROMPT
BASE_SYSTEM_PROMPT = DEFAULT_SYSTEM_PROMPT

_PROFILE_FIELDS = [
    ("name", "Creator name"),
    ("bio", "Bio"),
    ("texting_style", "Texting style"),
    ("example_messages", "Example messages from the creator (match this voice)"),
    ("soft_close", "Soft-close style"),
    ("common_phrases", "Phrases the creator commonly uses"),
    ("never_phrases", "Phrases the creator never wants used"),
    ("hard_boundaries", "Hard boundaries"),
    ("soft_boundaries", "Soft boundaries"),
    ("pushy_handling", "How the creator handles pushy/disrespectful people"),
    ("escalate_topics", "Topics that must escalate to the creator"),
    ("rate_style", "How the creator talks about rates"),
    ("availability_style", "Availability style"),
    ("never_logistics", "Logistics the creator never wants discussed"),
    ("extra", "Additional voice notes"),
]


def _parse_profile(raw: Any) -> Optional[dict[str, Any]]:
    if isinstance(raw, dict):
        return raw if raw else None
    if isinstance(raw, str) and raw.strip():
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) and parsed else None
        except json.JSONDecodeError:
            return None
    return None


def load_profile(path: Any = None) -> Optional[dict[str, Any]]:
    """Load a creator profile dict from a file path, dict, or JSON string.

    Returns None (never raises) if absent/invalid.
    """
    if isinstance(path, dict):
        return path if path else None
    if isinstance(path, str) and path.strip().startswith("{"):
        return _parse_profile(path)
    candidates: list[Path] = []
    if path:
        candidates.append(Path(path))
    candidates.append(Path(__file__).resolve().parent.parent / "config" / "creator_profile.json")
    candidates.append(Path("config") / "creator_profile.json")
    candidates.append(Path("creator_profile.json"))
    for candidate in candidates:
        try:
            if candidate.is_file():
                data = json.loads(candidate.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data:
                    return data
        except (OSError, json.JSONDecodeError):
            continue
    return None


# Backwards-compat alias
load_creator_profile = load_profile


def _profile_block(profile: dict[str, Any]) -> str:
    lines: list[str] = []
    for key, label in _PROFILE_FIELDS:
        value = str(profile.get(key, "") or "").strip()
        if value:
            lines.append(f"{label}: {value}")
    return "\n".join(lines)


def build_system_prompt(profile: Any = None) -> str:
    """Assemble the effective system prompt. Profile overrides the default."""
    loaded = _parse_profile(profile) if profile else None
    if loaded is None and profile is None:
        loaded = load_profile()
    if not loaded:
        return DEFAULT_SYSTEM_PROMPT
    block = _profile_block(loaded)
    if not block:
        return DEFAULT_SYSTEM_PROMPT
    return DEFAULT_SYSTEM_PROMPT + "\n\nCreator profile (follow this voice exactly):\n" + block


def build_persona_prompt(profile: Any = None, path: Optional[str] = None) -> str:
    return build_system_prompt(profile if profile is not None else load_profile(path))


def build_messages(
    system_prompt: str,
    history: list[Message],
    user_text: str,
    *,
    window: int = 8,
) -> list[dict[str, str]]:
    messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-window:]:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": user_text})
    return messages
