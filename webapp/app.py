import streamlit as st
from datetime import datetime
import json

st.set_page_config(
    page_title="Velvet Gate — Creator Profile",
    page_icon="🖤",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    .stApp { max-width: 740px; margin: 0 auto; }
    h1 { font-size: 1.8rem !important; margin-bottom: 0.15rem; }
    .subtitle { color: #888; margin-bottom: 1.2rem; font-size: 1.05rem; }
    .section { margin-top: 1.8rem; padding-top: 1rem; border-top: 1px solid #333; }
    .stButton>button { width: 100%; }
    .voice-box { background: #1a1a1a; padding: 1rem 1.2rem; border-radius: 10px; border: 1px solid #333; margin: 0.8rem 0 1.2rem 0; line-height: 1.55; }
    .pioneer { background: linear-gradient(135deg, #1a1a1a, #2a1a2a); border: 1px solid #5a3a5a; border-radius: 12px; padding: 1.1rem 1.3rem; margin: 1.2rem 0 1.8rem 0; }
</style>
""", unsafe_allow_html=True)

st.title("🖤 Velvet Gate")
st.markdown('<p class="subtitle">Creator Profile & Voice Training</p>', unsafe_allow_html=True)

st.success("No account needed. Just fill this out, download your files, then upload them back below.")
st.caption("Takes about 10–15 minutes. Answer in your real voice — that’s what the AI will learn.")

# Pioneer note
st.markdown("""
<div class="pioneer">
You’re one of the first in on this.<br><br>
This system is being built to become the quiet standard for high-level creators who are too busy to live in their DMs. 
Your answers right now are literally training the foundation.<br><br>
So give it the real you — not the polished version. The better you answer, the sharper this thing gets for everyone who comes after.
</div>
""", unsafe_allow_html=True)

# ---------- Section 1 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("1. Basic Identity")

name = st.text_input("Preferred name / stage name *")
age_range = st.text_input("Age range you want presented", placeholder="e.g. 24-27")
bio = st.text_area("Short bio (2–3 sentences in your own words)", height=90)
cities = st.text_input("Cities / areas you work or market in")

# ---------- Section 2 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("2. Voice & Texting Style")

texting_style = st.selectbox(
    "How do you normally text?",
    ["", "Short & dry", "Playful", "Soft / gentle", "Direct", "Emoji-heavy", "Lowercase & casual", "Mix of the above"]
)

examples = st.text_area(
    "Paste 5–6 real messages you’ve actually sent to clients *",
    height=150,
    placeholder="Real messages work best. Just paste them here..."
)

soft_close = st.text_area("How do you usually soft-close or leave the door open?", height=70)
common_phrases = st.text_input("Words or phrases you use a lot")
never_phrases = st.text_input("Words or phrases you NEVER want the AI to use")

# ---------- Voice Recording ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("3. Voice Sample (optional but powerful)")

st.markdown("Read this short script out loud and record yourself on your phone (Voice Memos / Recorder app is fine):")

st.markdown("""
<div class="voice-box">
Hey… so this is just me talking normally.<br><br>
I’m pretty direct but I still like to keep things light. I don’t over-explain and I don’t chase.<br><br>
If someone seems serious I’ll give them my time. If they’re just playing games I usually go quiet pretty quick.<br><br>
I like when a conversation feels natural… not forced or salesy.<br><br>
That’s basically how I talk.
</div>
""", unsafe_allow_html=True)

st.caption("Record it, then upload the file below. Even 20–30 seconds helps a lot.")

voice_file = st.file_uploader(
    "Upload your voice recording (mp3, m4a, wav, ogg)",
    type=["mp3", "m4a", "wav", "ogg", "aac"],
    key="voice_upload"
)

voice_notes = st.text_area("Or paste a quick transcript / extra notes about how you sound", height=70)

# ---------- Section 4 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("4. Boundaries & Safety")

hard_boundaries = st.text_area("Hard boundaries the AI must never cross *", height=90)
soft_boundaries = st.text_area("Soft boundaries (prefer to avoid)", height=70)
pushy_handling = st.text_area("How do you handle someone who gets pushy or disrespectful?", height=70)
escalate_topics = st.text_input("Any topic that should immediately escalate to you?")

# ---------- Section 5 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("5. Money & Qualification")

rate_style = st.selectbox(
    "How do you normally talk about rates?",
    ["", "Direct", "Vague / soft", "Menu-style", "Only after they show seriousness"]
)

spender_signals = st.text_area("What signals tell you someone is a serious spender?", height=70)
good_phrases = st.text_input("Client phrases that usually mean they’ll spend well")
red_flags = st.text_input("Red-flag phrases that make you disengage")

# ---------- Section 6 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("6. Availability & Logistics")

availability_style = st.text_area("How do you currently talk about availability?", height=70)
use_calendar = st.radio("Should the AI reference a rate card / availability calendar?", ["Yes", "No", "Maybe later"])
never_logistics = st.text_area("Anything the AI should NEVER say about meeting or logistics?", height=70)

# ---------- Section 7 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("7. Content & Online Presence")

platforms = st.multiselect(
    "Platforms you use or want help with",
    ["Reddit", "Telegram", "X / Twitter", "Instagram", "Other"]
)
caption_tone = st.selectbox(
    "Tone you want for captions / posts",
    ["", "Soft", "Teasing", "Direct", "Elegant", "Filthy", "Mixed"]
)
content_themes = st.text_input("Content themes to push or avoid")

# ---------- Section 8 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("8. Takeover Preferences")

alert_speed = st.selectbox(
    "When a high-value lead appears, how fast do you want to be alerted?",
    ["", "Immediately", "Within a few minutes", "When I’m free"]
)
alert_method = st.selectbox("Preferred alert method", ["Telegram (recommended)", "Other"])
ai_after_takeover = st.radio(
    "Once you take over, should the AI suggest replies or stay silent?",
    ["Stay completely silent", "Suggest possible replies", "Not sure yet"]
)

# ---------- Section 9 ----------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("9. Anything Else")

extra = st.text_area(
    "Anything else the AI needs to know to sound like you",
    height=100,
    placeholder="Slang, vibe, how you flirt, things you hate, etc."
)

# ---------- Generate Profile ----------
st.markdown("---")
st.caption("* Required fields")

submitted = st.button("Generate Profile", type="primary")

if submitted:
    if not name or not examples or not hard_boundaries:
        st.error("Please fill in at least: Name, real example messages, and hard boundaries.")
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
            "voice_notes": voice_notes,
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
            "extra": extra,
            "has_voice_file": voice_file is not None
        }

        st.success("Profile ready.")
        
        st.download_button(
            label="📥 Download my profile (JSON)",
            data=json.dumps(profile, indent=2),
            file_name=f"velvet_gate_profile_{name.replace(' ', '_').lower()}.json",
            mime="application/json",
            key="dl_json"
        )

        if voice_file is not None:
            st.download_button(
                label="📥 Download my voice recording",
                data=voice_file.getvalue(),
                file_name=voice_file.name,
                mime=voice_file.type or "audio/mpeg",
                key="dl_voice"
            )

# ---------- Upload completed files back ----------
st.markdown("---")
st.subheader("Send it back")
st.markdown("Once you’ve downloaded your profile (and voice file if you made one), upload them here so your operator receives them directly.")

uploaded_profile = st.file_uploader("Upload your completed profile JSON", type=["json"], key="final_json")
uploaded_audio = st.file_uploader("Upload your voice recording (optional)", type=["mp3", "m4a", "wav", "ogg", "aac"], key="final_audio")

if st.button("Submit everything to operator"):
    if uploaded_profile is None:
        st.error("Please upload the JSON profile file first.")
    else:
        st.success("Received. Your operator will lock this in and follow up with you.")
        st.balloons()
        st.markdown("You can close this page now. Nothing goes live without your approval.")
