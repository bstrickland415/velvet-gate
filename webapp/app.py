import streamlit as st
from datetime import datetime
import json

st.set_page_config(
    page_title="Velvet Gate — Creator Profile",
    page_icon="🖤",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Minimal clean styling
st.markdown("""
<style>
    .stApp { max-width: 720px; margin: 0 auto; }
    h1 { font-size: 1.8rem !important; margin-bottom: 0.2rem; }
    .subtitle { color: #888; margin-bottom: 2rem; }
    .section { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #333; }
    .stButton>button { width: 100%; }
</style>
""", unsafe_allow_html=True)

st.title("🖤 Velvet Gate")
st.markdown('<p class="subtitle">Creator Profile & Voice Training</p>', unsafe_allow_html=True)

st.info("This takes about 8–12 minutes. Answer honestly — the AI will use your real style.")

# ---------- Section 1 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("1. Basic Identity")

name = st.text_input("Preferred name / stage name")
age_range = st.text_input("Age range you want presented", placeholder="e.g. 24-27")
bio = st.text_area("Short bio (2–3 sentences in your own words)", height=100)
cities = st.text_input("Cities / areas you work or market in")

# ---------- Section 2 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("2. Voice & Texting Style")

texting_style = st.selectbox(
    "How do you normally text?",
    ["", "Short & dry", "Playful", "Soft / gentle", "Direct", "Emoji-heavy", "Lowercase & casual", "Mix of the above"]
)

examples = st.text_area(
    "Paste 5–6 real messages you’ve actually sent to clients (best if real)",
    height=160,
    placeholder="Just paste them here, one after another..."
)

soft_close = st.text_area("How do you usually soft-close or leave the door open?", height=80)
common_phrases = st.text_input("Words or phrases you use a lot")
never_phrases = st.text_input("Words or phrases you NEVER want the AI to use")

# ---------- Section 3 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("3. Boundaries & Safety")

hard_boundaries = st.text_area("Hard boundaries the AI must never cross", height=100)
soft_boundaries = st.text_area("Soft boundaries (prefer to avoid)", height=80)
pushy_handling = st.text_area("How do you handle someone who gets pushy or disrespectful?", height=80)
escalate_topics = st.text_input("Any topic that should immediately escalate to you?")

# ---------- Section 4 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("4. Money & Qualification")

rate_style = st.selectbox(
    "How do you normally talk about rates?",
    ["", "Direct", "Vague / soft", "Menu-style", "Only after they show seriousness"]
)

spender_signals = st.text_area("What signals tell you someone is a serious spender?", height=80)
good_phrases = st.text_input("Client phrases that usually mean they’ll spend well")
red_flags = st.text_input("Red-flag phrases that make you disengage")

# ---------- Section 5 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("5. Availability & Logistics")

availability_style = st.text_area("How do you currently talk about availability?", height=80)
use_calendar = st.radio("Should the AI reference a rate card / availability calendar?", ["Yes", "No", "Maybe later"])
never_logistics = st.text_area("Anything the AI should NEVER say about meeting or logistics?", height=80)

# ---------- Section 6 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("6. Content & Online Presence")

platforms = st.multiselect(
    "Platforms you use or want help with",
    ["Reddit", "Telegram", "X / Twitter", "Instagram", "Other"]
)
caption_tone = st.selectbox(
    "Tone you want for captions / posts",
    ["", "Soft", "Teasing", "Direct", "Elegant", "Filthy", "Mixed"]
)
content_themes = st.text_input("Content themes to push or avoid")

# ---------- Section 7 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("7. Takeover Preferences")

alert_speed = st.selectbox(
    "When a high-value lead appears, how fast do you want to be alerted?",
    ["", "Immediately", "Within a few minutes", "When I’m free"]
)
alert_method = st.selectbox("Preferred alert method", ["Telegram (recommended)", "Other"])
ai_after_takeover = st.radio(
    "Once you take over, should the AI suggest replies or stay silent?",
    ["Stay completely silent", "Suggest possible replies", "Not sure yet"]
)

# ---------- Section 8 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("8. Anything Else")

extra = st.text_area(
    "Anything else the AI needs to know to sound like you (extra notes, slang, vibe, etc.)",
    height=120
)

# ---------- Submit ----------
st.markdown("---")
submitted = st.button("Submit Profile", type="primary")

if submitted:
    if not name or not examples:
        st.error("Please at least fill in your name and some real example messages.")
    else:
        profile = {
            "submitted_at": datetime.utcnow().isoformat() + "Z",
            "name": name,
            "age_range": age_range,
            "bio": bio,
            "cities": cities,
            "texting_style": texting_style,
            "example_messages": examples,
            "soft_close": soft_close,
            "common_phrases": common_phrases,
            "never_phrases": never_phrases,
            "hard_boundaries": hard_boundaries,
            "soft_boundaries": soft_boundaries,
            "pushy_handling": pushy_handling,
            "escalate_topics": escalate_topics,
            "rate_style": rate_style,
            "spender_signals": spender_signals,
            "good_phrases": good_phrases,
            "red_flags": red_flags,
            "availability_style": availability_style,
            "use_calendar": use_calendar,
            "never_logistics": never_logistics,
            "platforms": platforms,
            "caption_tone": caption_tone,
            "content_themes": content_themes,
            "alert_speed": alert_speed,
            "alert_method": alert_method,
            "ai_after_takeover": ai_after_takeover,
            "extra": extra
        }

        st.success("Profile captured. Download it below and send the file to your operator.")
        st.download_button(
            label="Download my profile (JSON)",
            data=json.dumps(profile, indent=2),
            file_name=f"velvet_gate_profile_{name.replace(' ', '_').lower()}.json",
            mime="application/json"
        )
        st.balloons()
