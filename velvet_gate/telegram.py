"""Telegram outbound alert router (ADR-005). Never raises."""

from __future__ import annotations

from typing import Any, Optional
from urllib.parse import quote_plus

import requests

from velvet_gate.models import Message, ScoreResult

TELEGRAM_API_BASE = "https://api.telegram.org/bot{token}/sendMessage"


def build_takeover_link(config: Any, conversation_id: str) -> str:
    dashboard_url = (getattr(config, "dashboard_url", "") or "").strip()
    if not dashboard_url:
        return ""
    return f"{dashboard_url.rstrip('/')}/conversation/{quote_plus(conversation_id)}"


def format_alert_message(
    *,
    config: Any = None,
    conversation_id: str = "",
    score: Optional[ScoreResult] = None,
    summary: str = "",
    last_messages: Optional[list[Message]] = None,
    takeover_link: str = "",
) -> str:
    tier = score.tier if score else "high"
    score_value = score.score if score else 0
    reason = score.reason if score else ""
    lines = [
        f"Velvet Gate — New lead ({tier.upper()})",
        f"Score: {score_value}",
    ]
    if reason:
        lines.append(f"Reason: {reason}")
    if summary:
        lines.append(f"Summary: {summary[:200]}")
    for msg in (last_messages or [])[-3:]:
        lines.append(f"- {msg.role}: {msg.content[:150]}")
    if takeover_link:
        lines.append(f"Take over: {takeover_link}")
    return "\n".join(lines)


def send_high_alert(
    *,
    config: Any,
    conversation_id: str,
    score: ScoreResult,
    summary: str = "",
    last_messages: Optional[list[Message]] = None,
    takeover_link: str = "",
) -> str:
    """Returns 'sent' | 'skipped_no_credentials' | 'failed:<err>'. Never raises."""
    token = (getattr(config, "telegram_bot_token", None) or "").strip()
    chat_id = (getattr(config, "telegram_chat_id", None) or "").strip()
    if not token or not chat_id:
        return "skipped_no_credentials"
    link = takeover_link or build_takeover_link(config, conversation_id)
    text = format_alert_message(
        config=config,
        conversation_id=conversation_id,
        score=score,
        summary=summary,
        last_messages=last_messages,
        takeover_link=link,
    )
    try:
        resp = requests.post(
            TELEGRAM_API_BASE.format(token=token),
            json={"chat_id": chat_id, "text": text[:4000]},
            timeout=15,
        )
        if resp.ok:
            return "sent"
        try:
            detail = resp.json().get("description", resp.text[:120])
        except ValueError:
            detail = resp.text[:120]
        return f"failed:{resp.status_code}:{detail}"
    except Exception as exc:  # noqa: BLE001
        return f"failed:{exc}"


# Backwards-compat alias used by app.py
def build_alert_text(lead: dict[str, Any], takeover_url: str = "") -> str:
    fake_score = ScoreResult(
        score=int(lead.get("score", 0)),
        tier="high",  # type: ignore[arg-type]
        reason=str(lead.get("reason", "")),
        signals=list(lead.get("signals", []) or []),
        action="escalate",  # type: ignore[arg-type]
    )
    preview = str(lead.get("preview", "") or lead.get("message", "")).strip()
    return format_alert_message(score=fake_score, summary=preview, takeover_link=takeover_url)
