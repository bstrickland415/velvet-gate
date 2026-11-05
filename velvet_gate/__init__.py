"""Velvet Gate core package.

Phase 1 Step 1 Foundation:
- Neutral creator-concierge persona (no Vespera literals).
- Deterministic lead scoring (Low / Medium / High) + reason + signals.
- Safety refusal patterns + audit log.
- In-memory short-term memory + JSON regulars store.
- Outbound Telegram alert router.
"""

from .config import Config, load_config
from .core import handle_message
from .models import HandleResult, Message, ScoreResult
from .persona import (
    DEFAULT_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_messages,
    build_persona_prompt,
    build_system_prompt,
    load_creator_profile,
    load_profile,
)
from .scoring import SCORING_THRESHOLDS, score_lead, score_message, tier_for_score

__all__ = [
    "Config",
    "load_config",
    "handle_message",
    "Message",
    "ScoreResult",
    "HandleResult",
    "DEFAULT_SYSTEM_PROMPT",
    "SYSTEM_PROMPT",
    "build_system_prompt",
    "build_persona_prompt",
    "build_messages",
    "load_profile",
    "load_creator_profile",
    "score_message",
    "score_lead",
    "tier_for_score",
    "SCORING_THRESHOLDS",
]

__version__ = "0.1.0"
