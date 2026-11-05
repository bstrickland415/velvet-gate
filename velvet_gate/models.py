"""Shared types. No imports from other velvet_gate modules. Stdlib only."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Tier = Literal["low", "medium", "high"]
ScoreAction = Literal["soft_close", "keep_warm", "escalate"]


@dataclass
class Message:
    role: str  # "user" | "assistant" | "system"
    content: str


@dataclass
class ScoreResult:
    score: int  # 0-100
    tier: Tier
    reason: str  # one-line human explanation
    signals: list[str] = field(default_factory=list)
    action: ScoreAction = "soft_close"


@dataclass
class HandleResult:
    reply: str
    score: ScoreResult
    conversation_id: str
    alert_status: str  # "sent" | "skipped_no_credentials" | "skipped_not_high" | "skipped_already_alerted" | "failed:<err>"
    refused: bool = False
    escalated: bool = False
    audit_id: str = ""
