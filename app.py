import uuid
from datetime import datetime
import streamlit as st

from velvet_gate import core, persona
from velvet_gate.config import load_config
from velvet_gate.store import Stores

st.set_page_config(
    page_title="Velvet Gate",
    page_icon="🖤",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ========== CUSTOM CSS — dark professional look ==========
st.markdown("""
<style>
    /* Global dark theme */
    .stApp {
        background-color: #0e0e0f;
        color: #e8e6e3;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #141416;
        border-right: 1px solid #2a2a2e;
    }
    section[data-testid="stSidebar"] .stMarkdown {
        color: #c9c5c0;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #f5f2ed !important;
        font-weight: 600;
        letter-spacing: -0.02em;
    }
    
    /* Metrics */
    [data-testid="stMetric"] {
        background: #1a1a1d;
        border: 1px solid #2c2c30;
        border-radius: 12px;
        padding: 12px 16px;
    }
    [data-testid="stMetricLabel"] {
        color: #9a9590 !important;
    }
    [data-testid="stMetricValue"] {
        color: #f0ebe3 !important;
    }
    
    /* Chat messages */
    [data-testid="stChatMessage"] {
        background-color: #161618;
        border: 1px solid #2a2a2e;
        border-radius: 14px;
        padding: 12px 16px;
        margin-bottom: 8px;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 500;
        border: 1px solid #3a3a40;
        transition: all 0.15s ease;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #8b5a2b, #c9a66b);
        color: #0e0e0f;
        border: none;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #a06d35, #ddb87a);
        color: #0e0e0f;
    }
    
    /* Status banners */
    .status-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.03em;
    }
    .pill-high { background: #2a1f0a; color: #e8c07a; border: 1px solid #5c4218; }
    .pill-medium { background: #1f1f12; color: #c9c07a; border: 1px solid #4a4818; }
    .pill-low { background: #1a1a1d; color: #8a8580; border: 1px solid #333; }
    .pill-takeover { background: #2a1212; color: #e07a7a; border: 1px solid #5c2828; }
    .pill-live { background: #122a18; color: #7ae09a; border: 1px solid #285c38; }
    
    /* Hide default streamlit footer noise */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
    
    /* Input */
    .stChatInput {
        border-radius: 12px !important;
    }
    
    /* Dividers */
    hr {
        border-color: #2a2a2e !important;
    }
</style>
""", unsafe_allow_html=True)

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
ks = st.session_state.stores.kill_switches

def call_persona_llm(user_message: str):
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

def start_new_conversation():
    st.session_state.conversation_id = f"chat-{uuid.uuid4().hex[:8]}"
    st.session_state.current_chat = []
    st.rerun()

# ========== SIDEBAR ==========
with st.sidebar:
    st.markdown("### 🖤 Velvet Gate")
    st.caption("High-ticket creator concierge")
    st.markdown("---")
    
    page = st.radio(
        "Navigate",
        ["Chat", "Dashboard", "Settings"],
        label_visibility="collapsed",
    )
    
    st.markdown("---")
    
    if st.button("＋ New Conversation", use_container_width=True):
        start_new_conversation()
    
    if ks.is_on("global"):
        st.error("Global Kill Switch ON")
    else:
        st.success("System Live")
    
    if PROFILE:
        st.markdown(f"**Active persona:** {PROFILE.get('name', 'Creator')}")
    
    st.markdown("---")
    st.caption("Demo mode · Pre-alpha")

# ========== CHAT PAGE ==========
if page == "Chat":
    col_title, col_status = st.columns([3, 1])
    with col_title:
        st.markdown("# Chat")
        if PROFILE:
            st.caption(f"Speaking as **{PROFILE.get('name', 'Creator')}**")
        else:
            st.caption("No creator profile loaded")
    
    is_taken_over = ks.is_on("global") or ks.is_on("conversation", st.session_state.conversation_id)
    
    with col_status:
        if is_taken_over:
            st.markdown('<span class="status-pill pill-takeover">TAKEOVER ACTIVE</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-pill pill-live">AI ACTIVE</span>', unsafe_allow_html=True)
    
    if is_taken_over:
        st.warning("You are in manual control of this conversation. AI responses are paused.")
        if st.button("Return control to AI", type="secondary"):
            ks.set("conversation", st.session_state.conversation_id, False)
            st.rerun()
    
    # Render history
    for msg in st.session_state.current_chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "assistant" and "meta" in msg:
                meta = msg["meta"]
                tier = meta.get("tier", "").lower()
                pill_class = "pill-high" if tier == "high" else "pill-medium" if tier == "medium" else "pill-low"
                st.markdown(
                    f'<span class="status-pill {pill_class}">{meta.get("tier", "")} · {meta["score"]}</span>  '
                    f'<span style="color:#7a7570;font-size:0.8rem">{meta.get("reason", "")}</span>',
                    unsafe_allow_html=True,
                )
    
    # Input
    if is_taken_over:
        st.info("Input disabled while you have taken over. Resume AI to continue automated replies.")
    else:
        if prompt := st.chat_input("Message as a potential client..."):
            st.session_state.current_chat.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.write(prompt)
            
            result = call_persona_llm(prompt)
            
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
                tier = result["tier"].lower()
                pill_class = "pill-high" if tier == "high" else "pill-medium" if tier == "medium" else "pill-low"
                st.markdown(
                    f'<span class="status-pill {pill_class}">{result["tier"]} · {result["score"]}</span>  '
                    f'<span style="color:#7a7570;font-size:0.8rem">{result.get("reason", "")}</span>',
                    unsafe_allow_html=True,
                )
            
            # Update conversation list for dashboard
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
            st.session_state.conversations = [
                c for c in st.session_state.conversations if c["id"] != st.session_state.conversation_id
            ]
            st.session_state.conversations.append(conv_entry)

# ========== DASHBOARD ==========
elif page == "Dashboard":
    st.markdown("# Dashboard")
    st.caption("Ranked leads · one-click takeover · kill switches")
    
    # Global kill switch
    global_on = ks.is_on("global")
    col1, col2 = st.columns([4, 1])
    with col1:
        if global_on:
            st.error("**GLOBAL KILL SWITCH ACTIVE** — All AI responses paused.")
        else:
            st.success("System operational")
    with col2:
        new_global = st.toggle("Kill Switch", value=global_on)
        if new_global != global_on:
            ks.set("global", "on", new_global)
            st.rerun()
    
    st.markdown("---")
    
    total = len(st.session_state.conversations)
    high = len([c for c in st.session_state.conversations if c.get("tier") == "high"])
    avg = sum(c["score"] for c in st.session_state.conversations) / total if total else 0
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Chats", total)
    m2.metric("High Leads", high)
    m3.metric("Avg Score", f"{avg:.0f}")
    
    st.markdown("### Live Ranked Leads")
    
    if not st.session_state.conversations:
        st.info("No conversations yet. Go to **Chat** and start talking to generate leads.")
    else:
        ranked = sorted(st.session_state.conversations, key=lambda c: c.get("score", 0), reverse=True)
        
        for conv in ranked:
            tier = conv.get("tier", "low")
            is_taken = ks.is_on("conversation", conv["id"])
            
            with st.container():
                c1, c2, c3 = st.columns([5, 2, 2])
                with c1:
                    pill = "pill-high" if tier == "high" else "pill-medium" if tier == "medium" else "pill-low"
                    st.markdown(
                        f'<span class="status-pill {pill}">{tier.upper()} · {conv["score"]}</span>  '
                        f'**{conv["timestamp"]}** — {conv["preview"]}...',
                        unsafe_allow_html=True,
                    )
                    if conv.get("reason"):
                        st.caption(conv["reason"])
                with c2:
                    if is_taken:
                        st.markdown('<span class="status-pill pill-takeover">TAKEOVER</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="status-pill pill-live">AI</span>', unsafe_allow_html=True)
                with c3:
                    if is_taken:
                        if st.button("Resume AI", key=f"resume_{conv['id']}", use_container_width=True):
                            ks.set("conversation", conv["id"], False)
                            st.rerun()
                    else:
                        if st.button("Take Over", key=f"take_{conv['id']}", type="primary", use_container_width=True):
                            ks.set("conversation", conv["id"], True)
                            st.rerun()
                st.markdown("---")

# ========== SETTINGS ==========
elif page == "Settings":
    st.markdown("# Settings")
    st.caption("Active system prompt and loaded profile")
    
    st.text_area("Effective System Prompt", value=EFFECTIVE_PROMPT, height=320)
    
    if PROFILE:
        st.success(f"Profile loaded: **{PROFILE.get('name', 'Creator')}**")
        st.json(PROFILE)
    else:
        st.warning("No creator profile found. Place `config/creator_profile.json` in the repo.")
