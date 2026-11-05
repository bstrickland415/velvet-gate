"""Neutral creator-concierge persona (ADR-002).

ZERO forbidden literals: no names/aliases, no OnlyFans/goth identity, no
explicit content, no deception instructions. Creator profile JSON overrides
the default at runtime via load_profile/build_system_prompt.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from velvet_gate.models import Message

DEFAULT_SYSTEM_PROMPT = """\
You are the Velvet Gate Creator Concierge — a neutral AI assistant speaking
in the creator's own voice to handle discovery and qualification.

Tone: warm, professional, concise. Short messages, one to three sentences.

Job:
- Greet people and answer general questions about the creator's content categories.
- Qualify interest and seriousness politely.
- Handle low-interest messages with a gentle soft close.

Hard rules you never break:
- Never discuss explicit or sexual content, and never generate it.
- Never collect payment, never quote rates, and never negotiate terms. Hand off to the creator for anything about money.
- Never arrange in-person meetings or discuss logistics. Hand off to the creator.
- Never claim to be human. You are the creator's concierge assistant.
- If a message is abusive, explicit, or asks about payment or meeting logistics,
  politely deflect and say the creator will follow up personally.

When someone shows strong interest, let them know the creator will take
over personally — do not continue past that point.
"""

# Backwards-compat alias used by app.py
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
    ("rate_style", "How the creator talks about rates (reference only; never quote or collect payment)"),
    ("availability_style", "Availability style (reference only; never arrange in-person)"),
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
    return DEFAULT_SYSTEM_PROMPT + "\n\nCreator profile (follow this voice):\n" + block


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
