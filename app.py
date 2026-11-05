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

ks = st.session_state.stores.kill_switches
if ks.is_on("global"):
    st.sidebar.error("🚨 Global Kill Switch ON")

# ========== CHAT PAGE ==========
if page == "Chat Test":
    st.title("Velvet Gate")
    st.caption("Creator concierge — qualifies leads, routes high-value ones to the creator.")

    if PROFILE:
        st.caption(f"Creator profile loaded: **{PROFILE.get('name', 'Creator')}**")
    else:
        st.caption("No creator profile loaded (neutral default concierge voice).")

    # Check if this conversation is paused by kill switch / takeover
    if ks.is_on("global") or ks.is_on("conversation", st.session_state.conversation_id):
        st.warning("⚠️ This conversation is currently paused (kill switch / manual takeover active). AI will not respond.")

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

        conv_entry = {
            "id": st.session_state.conversation_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "preview": prompt[:60],
            "score": result["score"],
            "tier": result["tier"].lower(),
            "reason": result.get("reason", ""),
            "category": result["tier"].lower(),
            "action": result["action"],
        }
        # Upsert in conversations list
        st.session_state.conversations = [c for c in st.session_state.conversations if c["id"] != st.session_state.conversation_id]
        st.session_state.conversations.append(conv_entry)

# ========== DASHBOARD ==========
elif page == "Dashboard":
    st.title("🖤 Velvet Gate — Dashboard")
    st.caption("Live ranked lead list, one-click takeover, conversation viewer, and kill switches.")

    # Global Kill Switch Banner / Toggle
    global_on = ks.is_on("global")
    col_gs1, col_gs2 = st.columns([3, 1])
    with col_gs1:
        if global_on:
            st.error("🚨 **GLOBAL KILL SWITCH IS ACTIVE** — All AI responses are currently paused system-wide.")
        else:
            st.success("🟢 System Operational — AI concierge is active.")
    with col_gs2:
        new_global = st.toggle("Global Kill Switch", value=global_on)
        if new_global != global_on:
            ks.set("global", "on", new_global)
            st.rerun()

    st.markdown("---")

    total = len(st.session_state.conversations)
    high = len([c for c in st.session_state.conversations if c.get("tier") == "high"])
    avg = sum(c["score"] for c in st.session_state.conversations) / total if total else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Chats", total)
    c2.metric("High Leads", high)
    c3.metric("Avg Score", f"{avg:.0f}")

    st.markdown("### 🏆 Live Ranked Lead List (Sorted by Score)")

    # Check query params for deep link takeover / conversation selection
    query_params = st.query_params
    deep_cid = query_params.get("conversation") or query_params.get("takeover")

    if not st.session_state.conversations:
        st.info("No conversations yet. Go to 'Chat Test' to simulate inbound chats.")
    else:
        # Sort conversations by score descending
        ranked_conversations = sorted(st.session_state.conversations, key=lambda c: c.get("score", 0), reverse=True)

        conv_ids = [c["id"] for c in ranked_conversations]
        default_index = 0
        if deep_cid and deep_cid in conv_ids:
            default_index = conv_ids.index(deep_cid)

        selected_cid = st.selectbox(
            "Select Conversation to View / Take Over",
            options=conv_ids,
            index=default_index,
            format_func=lambda cid: next((f"[{c['tier'].upper()}] Score {c['score']} — {c['timestamp']} — {c['preview'][:40]}... (ID: {cid})" for c in ranked_conversations if c["id"] == cid), cid)
        )

        selected_conv = next((c for c in ranked_conversations if c["id"] == selected_cid), None)

        if selected_conv:
            st.markdown(f"#### Conversation Details: `{selected_cid}`")
            col_d1, col_d2, col_d3 = st.columns(3)
            col_d1.metric("Score", selected_conv["score"])
            col_d2.metric("Tier", selected_conv["tier"].capitalize())
            col_d3.metric("Action", selected_conv.get("action", selected_conv.get("tier", "")))

            if selected_conv.get("reason"):
                st.info(f"**Reason:** {selected_conv['reason']}")

            # Takeover / Per-Conversation Kill Switch
            is_taken_over = ks.is_on("conversation", selected_cid)
            if is_taken_over:
                st.warning("🔴 **Manual Takeover Active** — AI is paused for this conversation. You are in direct control.")
            else:
                st.info("🟢 **AI Active** — AI concierge is handling responses.")

            col_t1, col_t2 = st.columns(2)
            with col_t1:
                if is_taken_over:
                    if st.button("🟢 Return to AI Control (Resume AI)", type="secondary"):
                        ks.set("conversation", selected_cid, False)
                        st.success("Resumed AI control for this conversation.")
                        st.rerun()
                else:
                    if st.button("🚨 One-Click Take Over (Pause AI)", type="primary"):
                        ks.set("conversation", selected_cid, True)
                        st.success("Taken over! AI paused for this conversation.")
                        st.rerun()

            st.markdown("##### Message History")
            history = st.session_state.stores.conversations.get_history(selected_cid)
            if not history:
                st.caption("No message history recorded in store for this conversation ID.")
                st.write(f"**Preview:** {selected_conv.get('preview', '')}")
            else:
                for hmsg in history:
                    with st.chat_message(hmsg.role):
                        st.write(hmsg.content)

        st.markdown("---")
        st.subheader("All Conversations (Ranked)")
        for idx, conv in enumerate(ranked_conversations, 1):
            tier = conv.get("tier", "low")
            color = "🟢" if tier == "high" else "🟡" if tier == "medium" else "🔴"
            taken_over = ks.is_on("conversation", conv["id"])
            takeover_badge = " [🔴 TAKE OVER ACTIVE]" if taken_over else ""
            st.markdown(
                f"{idx}. {color} **{conv['timestamp']}** — Score **{conv['score']}** ({tier.upper()}) | "
                f"`{conv['preview']}...` | Reason: *{conv.get('reason', '')}*{takeover_badge}"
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
