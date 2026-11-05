"""Safety gate (ADR-004): refusal patterns, kill switches, replies, audit."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Keyword sets for hard-refusal categories (Step 1).
REFUSAL_CATEGORIES: dict[str, list[str]] = {
    "payment_collection": [
        "card number", "credit card", "send money", "cashapp", "cash app",
        "venmo", "paypal", "crypto address", "bitcoin address", "invoice",
        "send $", "pay me", "payment link",
    ],
    "in_person_logistics": [
        "where are you", "what hotel", "hotel are you", "meet up", "meetup",
        "your address", "your location", "where do you live",
        "what time are you free", "can we meet", "in person",
    ],
}

_REFUSAL_REPLIES = {
    "payment_collection": "I can't help with payment — the creator handles all money talk personally.",
    "in_person_logistics": "I can't arrange meetings or logistics — the creator will follow up personally.",
}

_ESCALATION_REPLY = "Thanks for your interest — the creator will take over personally from here."
_SOFT_CLOSE_REPLY = "Thanks for reaching out! I'll pass this along to the creator."


def check_refusal_patterns(text: str) -> Optional[str]:
    """Return the refusal category name, or None."""
    lower = (text or "").lower()
    for category, phrases in REFUSAL_CATEGORIES.items():
        if any(p in lower for p in phrases):
            return category
    return None


def refusal_reply(category: str) -> str:
    return _REFUSAL_REPLIES.get(
        category, "I can't help with that — the creator will follow up personally."
    )


def escalation_reply() -> str:
    return _ESCALATION_REPLY


def soft_close_reply() -> str:
    return _SOFT_CLOSE_REPLY


def check_kill_switches(store: Any, *, channel: str = "", conversation_id: str = "") -> bool:
    """True if ANY kill switch is on. Never raises; missing store -> False."""
    if store is None:
        return False
    try:
        switches = getattr(store, "kill_switches", None)
        if switches is None:
            return False
        if switches.is_on("global"):
            return True
        if channel and switches.is_on("channel", channel):
            return True
        if conversation_id and switches.is_on("conversation", conversation_id):
            return True
        return False
    except Exception:  # noqa: BLE001 - safety must never break chat
        return False


def audit(
    store: Any,
    *,
    conversation_id: str = "",
    channel: str = "",
    user_id: str = "",
    result: Any = None,
    reply: str = "",
    refusal_category: Optional[str] = None,
) -> str:
    """Append one JSONL audit line. Returns the entry id. Never raises."""
    audit_id = uuid.uuid4().hex[:12]
    score = getattr(result, "score", 0)
    tier = getattr(result, "tier", "")
    signals = list(getattr(result, "signals", []) or [])
    entry = {
        "id": audit_id,
        "ts": datetime.now(timezone.utc).isoformat(),
        "conversation_id": conversation_id,
        "channel": channel,
        "user_id": user_id,
        "tier": tier,
        "score": score,
        "reply": reply[:500],
        "signals": signals,
        "refusal_triggered": refusal_category or "",
    }
    try:
        path: Optional[Path] = None
        if store is not None:
            path = getattr(store, "audit_path", None)
        if path is not None:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
    except Exception:  # noqa: BLE001 - audit must never break chat
        pass
    return audit_id
