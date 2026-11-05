"""End-to-end orchestrator (ADR-004 order). Never raises."""

from __future__ import annotations

from typing import Any, Optional

from velvet_gate import llm, persona, safety
from velvet_gate.config import Config, load_config
from velvet_gate.models import HandleResult, Message
from velvet_gate.scoring import score_message
from velvet_gate.store import Stores, already_alerted_high, mark_alerted_high
from velvet_gate.telegram import build_takeover_link, send_high_alert


def _get_config(config: Optional[Config]) -> Config:
    return config if config is not None else load_config()


def handle_message(
    *,
    text: str,
    conversation_id: str,
    channel: str = "chat_test",
    user_id: str = "anonymous",
    config: Optional[Config] = None,
    stores: Optional[Stores] = None,
) -> HandleResult:
    cfg = _get_config(config)
    st = stores if stores is not None else Stores(config=cfg)

    # 1. Kill switches — refuse before any LLM call.
    if safety.check_kill_switches(st, channel=channel, conversation_id=conversation_id):
        score = score_message(text, history=st.conversations.get_history(conversation_id))
        reply = "The assistant is currently paused."
        audit_id = safety.audit(
            st, conversation_id=conversation_id, channel=channel,
            user_id=user_id, result=score, reply=reply, refusal_category="kill_switch",
        )
        return HandleResult(reply, score, conversation_id, "skipped_kill_switch", refused=True, audit_id=audit_id)

    # 2. Refusal patterns — fixed safe reply, no LLM.
    category = safety.check_refusal_patterns(text)
    if category:
        score = score_message(text, history=st.conversations.get_history(conversation_id))
        reply = safety.refusal_reply(category)
        st.conversations.append(conversation_id, Message("user", text))
        st.conversations.append(conversation_id, Message("assistant", reply))
        audit_id = safety.audit(
            st, conversation_id=conversation_id, channel=channel,
            user_id=user_id, result=score, reply=reply, refusal_category=category,
        )
        return HandleResult(reply, score, conversation_id, "skipped_refused", refused=True, audit_id=audit_id)

    # 3. Score.
    history = st.conversations.get_history(conversation_id)
    is_returning = st.regulars.is_regular(user_id) if user_id != "anonymous" else False
    score = score_message(text, is_returning_user=is_returning, history=history)

    # 4. High -> forced escalation reply, no LLM.
    escalated = score.tier == "high"
    if escalated:
        reply = safety.escalation_reply()
    else:
        # 5. LLM call.
        try:
            profile = persona.load_profile(cfg.creator_profile_path)
            system_prompt = persona.build_system_prompt(profile)
            messages = persona.build_messages(system_prompt, history, text, window=cfg.history_window)
            reply = llm.chat_completion(cfg, messages)
        except llm.LLMError as exc:
            reply = f"Assistant unavailable: {exc}"

    # 6. High alert (deduped per conversation).
    alert_status = "skipped_not_high"
    if escalated:
        if already_alerted_high(st, conversation_id):
            alert_status = "skipped_already_alerted"
        else:
            link = build_takeover_link(cfg, conversation_id)
            alert_status = send_high_alert(
                config=cfg,
                conversation_id=conversation_id,
                score=score,
                summary=text[:200],
                last_messages=history[-3:],
                takeover_link=link,
            )
            mark_alerted_high(st, conversation_id)

    # 7. Record regular on High, append turns, audit.
    if escalated and user_id != "anonymous":
        st.regulars.record(user_id, score=score.score, tier=score.tier)
    st.conversations.append(conversation_id, Message("user", text))
    st.conversations.append(conversation_id, Message("assistant", reply))
    audit_id = safety.audit(
        st, conversation_id=conversation_id, channel=channel,
        user_id=user_id, result=score, reply=reply,
    )

    return HandleResult(
        reply=reply,
        score=score,
        conversation_id=conversation_id,
        alert_status=alert_status,
        refused=False,
        escalated=escalated,
        audit_id=audit_id,
    )
