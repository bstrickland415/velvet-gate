"""Central config. No business logic. Reads env, never raises."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# Scoring constants (ADR-003). scoring.py imports these, never literals.
SCORE_BASE = 25
MEDIUM_THRESHOLD = 40
HIGH_THRESHOLD = 70
RETURNING_USER_BONUS = 10
MONEY_SCORE = 78
LOW_INTENT_SCORE = 12
SERIOUSNESS_SCORE = 50

# LLM (ADR-007)
GROQ_MODEL = "llama-3.1-8b-instant"
LLM_TEMPERATURE = 0.92
LLM_MAX_TOKENS = 240
LLM_TIMEOUT = 30
HISTORY_WINDOW = 8


@dataclass
class Config:
    groq_api_key: Optional[str] = None
    groq_model: str = GROQ_MODEL
    temperature: float = LLM_TEMPERATURE
    max_tokens: int = LLM_MAX_TOKENS
    history_window: int = HISTORY_WINDOW
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    dashboard_url: str = ""
    creator_profile_path: Optional[str] = None
    data_dir: Path = Path("data")
    regulars_path: Path = Path("data") / "regulars.json"
    audit_path: Path = Path("data") / "audit.jsonl"


def _env(name: str) -> Optional[str]:
    value = os.getenv(name, "").strip()
    return value or None


def load_config() -> Config:
    data_dir = Path(os.getenv("VG_DATA_DIR", "data"))
    profile_path = (
        os.getenv("VG_CREATOR_PROFILE", "").strip()
        or os.getenv("CREATOR_PROFILE_PATH", "").strip()
        or None
    )
    if not profile_path:
        # Default: config/creator_profile.json next to this package's parent.
        candidate = Path(__file__).resolve().parent.parent / "config" / "creator_profile.json"
        if candidate.is_file():
            profile_path = str(candidate)
    return Config(
        groq_api_key=_env("GROQ_API_KEY"),
        telegram_bot_token=_env("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_env("TELEGRAM_CHAT_ID"),
        dashboard_url=os.getenv("VG_DASHBOARD_URL", "").strip(),
        creator_profile_path=profile_path,
        data_dir=data_dir,
        regulars_path=data_dir / "regulars.json",
        audit_path=data_dir / "audit.jsonl",
    )
