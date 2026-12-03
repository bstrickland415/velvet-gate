"""Deterministic lead scoring. No I/O, no LLM, no Streamlit.

Weights client language for spender potential more heavily.
"""

from __future__ import annotations

from typing import Optional

from velvet_gate import config as cfg
from velvet_gate.models import Message, ScoreResult

# Strong money / booking language
MONEY_SIGNALS = (
    "how much", "price", "cost", "rate", "rates", "custom", "buy", "pay",
    "payment", "subscription", "pack", "unlock", "budget", "spend",
    "charge", "costs", "fee", "fees", "deposit", "retainer",
)

# Clear booking / time commitment language (strong spender signal)
BOOKING_SIGNALS = (
    "book", "booking", "overnight", "a few hours", "couple hours",
    "two hours", "3 hours", "four hours", "this weekend", "tonight",
    "tomorrow", "thursday", "friday", "saturday", "available",
    "i want", "let’s do", "lets do", "i’m ready", "im ready",
    "ready to book", "how do we do this", "how does this work",
)

SERIOUSNESS_SIGNALS = (
    "serious", "interested", "tell me more", "details",
    "regular", "fan", "supporter", "gift", "exclusive",
)

LOW_INTENT_SIGNALS = (
    "free", "send nudes", "send pics", "just looking", "no money", "broke",
    "freebie", "cheap", "discount", "free stuff", "pics first", "prove you’re real",
)

CASUAL_OPENERS = ("lol", "haha", "hey", "hi", "hello", "yo", "whats up", "what's up")

SCORING_THRESHOLDS = {"medium": cfg.MEDIUM_THRESHOLD, "high": cfg.HIGH_THRESHOLD}


def tier_for_score(score: int) -> str:
    if score >= cfg.HIGH_THRESHOLD:
        return "high"
    if score >= cfg.MEDIUM_THRESHOLD:
        return "medium"
    return "low"


def _action_for_tier(tier: str) -> str:
    if tier == "high":
        return "escalate"
    if tier == "medium":
        return "keep_warm"
    return "soft_close"


def score_message(
    text: str,
    *,
    is_returning_user: bool = False,
    returning_user: bool = False,
    history: Optional[list[Message]] = None,
    sender_id: Optional[str] = None,
    profile: Optional[dict] = None,
) -> ScoreResult:
    """Score one inbound message. Pure and deterministic."""
    lower = (text or "").lower()
    signals: list[str] = []
    score = cfg.SCORE_BASE
    returning = bool(is_returning_user or returning_user)

    # Strong money language
    money_hits = [w for w in MONEY_SIGNALS if w in lower]
    if money_hits:
        score = max(score, cfg.MONEY_SCORE)
        signals.append("money_language")

    # Clear booking / time commitment language (even stronger)
    booking_hits = [w for w in BOOKING_SIGNALS if w in lower]
    if booking_hits:
        score = max(score, 82)
        if "money_language" not in signals:
            signals.append("money_language")
        signals.append("booking_intent")

    # Profile-specific good phrases
    for phrase in _profile_phrases(profile, "good_phrases"):
        if phrase and phrase in lower:
            score = max(score, 70)
            if "money_language" not in signals:
                signals.append("money_language")
            break

    # General seriousness
    serious_hits = [w for w in SERIOUSNESS_SIGNALS if w in lower]
    if serious_hits:
        score = max(score, cfg.SERIOUSNESS_SCORE)
        signals.append("seriousness")

    # Low intent / red flags
    low_hits = [w for w in LOW_INTENT_SIGNALS if w in lower]
    if low_hits:
        score = min(score, cfg.LOW_INTENT_SCORE)
        signals.append("low_intent")

    for phrase in _profile_phrases(profile, "red_flags"):
        if phrase and phrase in lower:
            score = min(score, 18)
            if "low_intent" not in signals:
                signals.append("low_intent")
            break

    # Returning user bonus
    if not returning and history and len(history) >= 2:
        user_turns = [m for m in history if m.role == "user"]
        if len(user_turns) >= 2:
            returning = True
    if returning:
        score = min(100, score + cfg.RETURNING_USER_BONUS)
        signals.append("returning_user")

    if not signals:
        if any(w in lower for w in CASUAL_OPENERS):
            signals.append("casual_opener")
        else:
            signals.append("no_intent_signal")

    tier = tier_for_score(score)
    reason = _reason(signals, score, tier)
    return ScoreResult(
        score=int(score),
        tier=tier,  # type: ignore[arg-type]
        reason=reason,
        signals=signals,
        action=_action_for_tier(tier),  # type: ignore[arg-type]
    )


def _reason(signals: list[str], score: int, tier: str) -> str:
    if "booking_intent" in signals:
        base = "clear booking / time intent"
    elif "money_language" in signals:
        base = "money or rate language detected"
    elif "low_intent" in signals:
        base = "low-intent language detected"
    elif "seriousness" in signals:
        base = "seriousness signal detected"
    elif "casual_opener" in signals:
        base = "casual opener, no intent signal"
    else:
        base = "no strong intent signal"
    if "returning_user" in signals:
        base += f"; returning user (+{cfg.RETURNING_USER_BONUS})"
    return f"{base} -> {tier} ({score})"


def _profile_phrases(profile: Optional[dict], key: str) -> list[str]:
    if not isinstance(profile, dict):
        return []
    raw = str(profile.get(key, "") or "")
    return [p.strip().lower() for p in raw.replace("\n", ",").split(",") if p.strip()]


# Backwards-compat alias
def score_lead(message: str, **kwargs) -> dict:
    result = score_message(message, **kwargs)
    return {
        "score": result.score,
        "tier": result.tier.capitalize(),
        "reason": result.reason,
        "signals": result.signals,
        "action": result.action,
        "returning_user": "returning_user" in result.signals,
    }
