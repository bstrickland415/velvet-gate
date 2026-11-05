import os
import uuid
from datetime import datetime
import streamlit as st

from velvet_gate import core, persona
from velvet_gate.config import load_config
from velvet_gate.store import Stores

st.set_page_config(
    page_title="Velvet Gate",
    page_icon="🖤",
    layout="wide"
)

# ========== CONFIG & STORES ==========
CONFIG = load_config()

if "stores" not in st.session_state:
    st.session_state.stores = Stores(config=CONFIG)
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = f"chat-{uuid.uuid4().hex[:8]}"
if "conversations" not in st.session_state:
    st.session_state.conversations = []
if "current_chat" not in st.session_state:
    st.session_state.current_chat = []

PROFILE = persona.load_profile(CONFIG.creator_profile_path)
EFFECTIVE_PROMPT = persona.build_system_prompt(PROFILE)

# Backwards-compatible call_persona_llm helper
def call_persona_llm(user_message: str, history: list):
    res = core.handle_message(
        text=user_message,
        conversation_id=st.session_state.conversation_id,
        config=CONFIG,
        stores=st.session_state.stores,
    )
    return {
        "reply": res.reply,
        "score": res.score.score,
        "tier": res.score.tier.capitalize(),
        "reason": res.score.reason,
        "signals": res.score.signals,
        "action": res.score.action,
        "category": res.score.tier,
        "alert_status": res.alert_status,
        "refused": res.refused,
        "escalated": res.escalated,
    }


# ========== SIDEBAR ==========
st.sidebar.title("🖤 Velvet Gate")
page = st.sidebar.radio("Go to", ["Chat Test", "Dashboard", "Settings"])

# ========== CHAT PAGE ==========
if page == "Chat Test":
    st.title("Velvet Gate")
    st.caption("Creator concierge — qualifies leads, routes high-value ones to the creator.")

    if PROFILE:
        st.caption(f"Creator profile loaded: **{PROFILE.get('name', 'Creator')}**")
    else:
        st.caption("No creator profile loaded (neutral default concierge voice).")

    for msg in st.session_state.current_chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "assistant" and "meta" in msg:
                meta = msg["meta"]
                st.caption(
                    f"Score: {meta['score']} ({meta.get('tier', meta.get('category'))}) | "
                    f"Action: {meta.get('action', '')} | Alert: {meta.get('alert_status', 'n/a')}\n\n"
                    f"Reason: {meta.get('reason', '')}"
                )

    if prompt := st.chat_input("Test inbound message..."):
        st.session_state.current_chat.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.write(prompt)

        result = call_persona_llm(prompt, st.session_state.current_chat)

        assistant_msg = {
            "role": "assistant",
            "content": result["reply"],
            "meta": {
                "score": result["score"],
                "tier": result["tier"],
                "reason": result.get("reason", ""),
                "signals": result.get("signals", []),
                "action": result["action"],
                "alert_status": result.get("alert_status", ""),
                "refused": result.get("refused", False),
                "escalated": result.get("escalated", False),
            }
        }
        st.session_state.current_chat.append(assistant_msg)

        with st.chat_message("assistant"):
            st.write(result["reply"])
            st.caption(
                f"Score: {result['score']} ({result['tier']}) | Action: {result['action']} | "
                f"Alert: {result.get('alert_status', '')}\n\nReason: {result.get('reason', '')}"
            )

        st.session_state.conversations.append({
            "id": st.session_state.conversation_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "preview": prompt[:60],
            "score": result["score"],
            "tier": result["tier"].lower(),
            "reason": result.get("reason", ""),
            "category": result["tier"].lower()
        })

# ========== DASHBOARD ==========
elif page == "Dashboard":
    st.title("Dashboard")

    total = len(st.session_state.conversations)
    high = len([c for c in st.session_state.conversations if c.get("tier") == "high"])
    avg = sum(c["score"] for c in st.session_state.conversations) / total if total else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Chats", total)
    c2.metric("High Leads", high)
    c3.metric("Avg Score", f"{avg:.0f}")

    st.subheader("Recent Conversations")
    if not st.session_state.conversations:
        st.info("No chats yet.")
    else:
        for conv in reversed(st.session_state.conversations[-20:]):
            tier = conv.get("tier", "low")
            color = "🟢" if tier == "high" else "🟡" if tier == "medium" else "🔴"
            st.write(
                f"{color} **{conv['timestamp']}** — Score {conv['score']} ({tier}) | "
                f"{conv['preview']}... | {conv.get('reason', '')}"
            )

# ========== SETTINGS ==========
elif page == "Settings":
    st.title("Settings")
    st.text_area("Effective System Prompt", value=EFFECTIVE_PROMPT, height=280)
    if PROFILE:
        st.success(f"Creator profile loaded from: {CONFIG.creator_profile_path}")
        st.json(PROFILE)
    else:
        st.info("No creator profile loaded. Place creator_profile.json in config/ "
                "or set VG_CREATOR_PROFILE to load a profile.")

st.sidebar.markdown("---")
st.sidebar.caption("Velvet Gate • Creator Concierge")
