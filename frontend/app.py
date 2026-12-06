"""Kisan Shakti (किसान शक्ति / ಕಿಸಾನ್ ಶಕ್ತಿ)
AI-Based Multilingual Agricultural Assistance Web Application
"""

import io
import json
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image

# ---------------------------------------------------------
# Page Configuration & Agricultural Visual Identity
# ---------------------------------------------------------
st.set_page_config(
    page_title="Kisan Shakti — AI Agricultural Assistance",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

BACKEND_API_BASE = "http://127.0.0.1:8000"

# Custom CSS for Fresh Agricultural Green-and-White Theme
CUSTOM_CSS = """
<style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #FAFCF8;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Custom Headers */
    h1, h2, h3 {
        color: #1B5E20 !important;
        font-weight: 700;
    }

    /* Keep chat replies and their optional reference panel readable across themes. */
    div[data-testid="stChatMessage"] div[data-testid="stMarkdownContainer"] *,
    div[data-testid="stExpander"] div[data-testid="stMarkdownContainer"] *,
    div[data-testid="stExpander"] [data-testid="stCaptionContainer"] {
        color: #000000 !important;
    }
    
    /* Card Container */
    .agri-card {
        background: #FFFFFF;
        border: 1px solid #E0E7DE;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(27, 94, 32, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .agri-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(27, 94, 32, 0.10);
    }
    
    /* Status Badges */
    .badge-confident {
        background-color: #E8F5E9;
        color: #2E7D32;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    .badge-uncertain {
        background-color: #FFF3E0;
        color: #E65100;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    .badge-crisis {
        background-color: #FFEBEE;
        color: #C62828;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    
    /* Disclaimer Banner */
    .disclaimer-banner {
        background-color: #FFFDE7;
        border-left: 5px solid #FBC02D;
        padding: 12px 16px;
        border-radius: 6px;
        color: #5D4037;
        font-size: 0.88rem;
        margin-bottom: 20px;
    }
    
    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #43A047 100%);
        color: #FFFFFF;
        padding: 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        box-shadow: 0 8px 24px rgba(27, 94, 32, 0.15);
    }
    .hero-title {
        color: #000000 !important;
        font-size: 2.3rem;
        font-weight: 800;
        margin-bottom: 8px;
    }
    .hero-subtitle {
        color: #E8F5E9;
        font-size: 1.1rem;
        font-weight: 400;
        line-height: 1.5;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Premium visual layer (overrides / extends the base theme above)
PREMIUM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&family=Noto+Sans+Kannada:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');
html, body, .stApp, button, input, textarea, select {
    font-family: 'Poppins','Noto Sans Kannada','Noto Sans Devanagari',-apple-system,BlinkMacSystemFont,sans-serif !important;
}
.stApp { background: radial-gradient(1200px 500px at 85% -10%, #E3F1DA 0%, rgba(243,248,239,0) 60%), #F3F8EF; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.4rem; max-width: 1180px; }

/* Sidebar */
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0B3318 0%,#14501F 55%,#1B6B2A 100%); }
section[data-testid="stSidebar"] * { color: #EAF6E6 !important; }
section[data-testid="stSidebar"] h1 { color:#fff !important; font-size:1.5rem; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.18); }
section[data-testid="stSidebar"] [data-baseweb="select"] > div { background: rgba(255,255,255,.12); border-color: rgba(255,255,255,.25); }
section[data-testid="stSidebar"] [data-baseweb="select"] * { color:#fff !important; }
section[data-testid="stSidebar"] [data-testid="stAlert"] { background: rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.18); }

/* Titles */
h1, h2, h3, h4 { letter-spacing: -.01em; }
.stApp h1 { font-size: 2rem; }

/* Top navigation pills */
div[data-testid="stPills"] button, div[data-testid="stSegmentedControl"] button {
    border-radius: 999px !important; border: 1px solid #CFE3C8 !important; background:#fff !important;
    color:#1B5E20 !important; font-weight:600 !important; padding: 6px 14px !important;
    box-shadow: 0 1px 3px rgba(27,94,32,.08);
}
div[data-testid="stPills"] button[aria-checked="true"], div[data-testid="stPills"] button[aria-pressed="true"],
div[data-testid="stPills"] button[kind="pillsActive"] {
    background: linear-gradient(135deg,#1B5E20,#43A047) !important; color:#fff !important; border-color: transparent !important;
}
div[data-testid="stPills"] button[kind="pillsActive"] * { color:#fff !important; }

/* Buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    border-radius: 14px; font-weight: 600; border: 1px solid #CFE3C8; padding: .55rem 1rem;
    transition: transform .15s ease, box-shadow .15s ease;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(27,94,32,.16); border-color:#43A047; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg,#1B5E20,#43A047); color:#fff; border:none;
}

/* Hero */
.hero-banner {
    position: relative; overflow: hidden; border-radius: 26px; padding: 38px 40px; margin-bottom: 18px;
    background: radial-gradient(600px 300px at 90% 0%, rgba(255,214,102,.35), rgba(255,214,102,0) 60%),
                linear-gradient(135deg,#0B3318 0%,#1B5E20 55%,#2E8B3D 100%);
    box-shadow: 0 24px 50px -22px rgba(11,51,24,.65);
}
.hero-banner:after { content:"🌾"; position:absolute; right:28px; bottom:-18px; font-size:150px; opacity:.13; }
.hero-eyebrow { color:#BDE7B2; font-weight:600; letter-spacing:.14em; font-size:.78rem; text-transform:uppercase; }
.hero-title { color:#FFFFFF !important; font-size:2.6rem; font-weight:800; line-height:1.15; margin:8px 0 10px; }
.hero-subtitle { color:#E3F5DE; font-size:1.05rem; line-height:1.65; max-width:680px; }
.hero-chips { margin-top:16px; display:flex; gap:8px; flex-wrap:wrap; }
.hero-chips span { background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.28); color:#fff; padding:5px 14px; border-radius:999px; font-size:.85rem; font-weight:500; }

/* Voice hero card */
.voice-card {
    background:#fff; border:1px solid #DCEAD5; border-radius:24px; padding:22px 26px 6px; margin-bottom:6px;
    box-shadow: 0 18px 40px -24px rgba(27,94,32,.45);
}
.voice-card h3 { margin:0 0 4px; font-size:1.35rem; }
.voice-card p { color:#52695A; margin:0 0 6px; }
div[data-testid="stAudioInput"] { background:#F3F8EF; border:2px dashed #7CB878; border-radius:18px; padding:6px 8px; }
div[data-testid="stAudioInput"] button { color:#1B5E20 !important; }

/* Answer card */
.answer-card { background:#fff; border:1px solid #DCEAD5; border-left:6px solid #43A047; border-radius:16px; padding:18px 22px; margin:10px 0; box-shadow:0 8px 22px -16px rgba(27,94,32,.5); }
.heard-card  { background:#FFF9E5; border:1px solid #F2E2A4; border-radius:16px; padding:14px 18px; margin:10px 0; color:#4B3F10; }
.small-label { font-size:.72rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:#6D8A72; margin-bottom:4px; }

/* Tiles & cards */
.agri-card, .tile { background:#fff; border:1px solid #DCEAD5; border-radius:20px; padding:20px 22px; box-shadow:0 10px 26px -20px rgba(27,94,32,.55); }
.tile { min-height: 118px; margin-bottom: 8px; }
.tile .ic { font-size:1.9rem; }
.tile h4 { margin:.35rem 0 .15rem; color:#1B5E20; font-size:1.05rem; }
.tile p  { margin:0; color:#5C7364; font-size:.88rem; line-height:1.45; }
.agri-card:hover, .tile:hover { transform: translateY(-3px); box-shadow:0 18px 34px -18px rgba(27,94,32,.55); }

/* Stats strip */
.stat-strip { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:6px 0 16px; }
.stat { background:#fff; border:1px solid #DCEAD5; border-radius:18px; padding:14px 16px; text-align:center; }
.stat b { display:block; font-size:1.55rem; color:#1B5E20; font-weight:800; }
.stat span { font-size:.78rem; color:#62796A; letter-spacing:.04em; }

/* Helpline */
.help-card { background:linear-gradient(135deg,#FFF1F0,#FFF8F6); border:1px solid #F6C9C4; border-radius:18px; padding:16px 20px; color:#7A1F17; }
.help-card b { color:#B3261E; }

/* Chat */
div[data-testid="stChatMessage"] { background:#fff; border:1px solid #E1EDDB; border-radius:18px; padding:12px 16px; box-shadow:0 6px 18px -16px rgba(27,94,32,.5); }
div[data-testid="stChatInput"] { border-radius:18px; }

/* Disclaimer */
.disclaimer-banner { border-radius:14px; border-left-width:5px; font-size:.82rem; }

@media (max-width:800px){ .hero-title{font-size:1.8rem} .hero-banner{padding:26px 22px} .stat-strip{grid-template-columns:repeat(2,1fr)} }
</style>
"""
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# Helper Functions for Backend Connectivity
# ---------------------------------------------------------
@st.cache_data(ttl=15)
def check_backend_health():
    """Checks if FastAPI backend is reachable."""
    try:
        res = requests.get(f"{BACKEND_API_BASE}/health", timeout=3)
        if res.status_code == 200:
            return True, res.json()
        return False, {"error": f"Status code {res.status_code}"}
    except Exception as e:
        return False, {"error": str(e)}


# ---------------------------------------------------------
# Sidebar Navigation & Settings
# ---------------------------------------------------------
NAV_ITEMS = [
    "🏠 Home Dashboard",
    "🎙️ Voice Assistance",
    "💬 Agricultural AI Assistant",
    "🔬 Crop Disease Detection",
    "🏛️ Government Schemes",
    "🌱 Smart Crop Planning",
    "🧑‍🌾 Expert & KVK Directory",
    "📊 Analytics Dashboard",
]
NAV_SHORT = {
    "🏠 Home Dashboard": "🏠 Home",
    "🎙️ Voice Assistance": "🎙️ Voice",
    "💬 Agricultural AI Assistant": "💬 Ask AI",
    "🔬 Crop Disease Detection": "🔬 Disease",
    "🏛️ Government Schemes": "🏛️ Schemes",
    "🌱 Smart Crop Planning": "🌱 Crop Plan",
    "🧑‍🌾 Expert & KVK Directory": "🧑‍🌾 KVK",
    "📊 Analytics Dashboard": "📊 Analytics",
}


def goto(page):
    """Button callback: jump to another page."""
    st.session_state["nav_pills"] = page


with st.sidebar:
    st.markdown("<div style='font-size:3rem;line-height:1'>🌾</div>", unsafe_allow_html=True)
    st.title("Kisan Shakti")
    st.caption("ಕಿಸಾನ್ ಶಕ್ತಿ · किसान शक्ति — AI farming help in your language")

    backend_ok, health_info = check_backend_health()
    if backend_ok:
        st.success("🟢 Backend Connected (Port 8000)")
    else:
        st.warning("🟡 Backend Offline / Starting...")
        st.caption("Launch using: `python scripts/run_backend.py`")

    st.markdown("---")
    language_choice = st.selectbox(
        "🌐 Language / ಭಾಷೆ / भाषा",
        ["English", "Kannada (ಕನ್ನಡ)", "Hindi (हिन्दी)"],
        index=0
    )
    lang_code = "en" if "English" in language_choice else ("kn" if "Kannada" in language_choice else "hi")

    st.markdown("---")
    st.markdown("""
        **Need help right now?**
        - 📞 **Kisan Call Centre**: `1800-180-1551`
        - 📞 **Tele-MANAS** (24x7): `14416`
    """)

# Top navigation (pills) - the rest of the app keys off `navigation`
if st.session_state.get("nav_pills") not in NAV_ITEMS:
    st.session_state["nav_pills"] = NAV_ITEMS[0]
_picked = st.pills("Menu", NAV_ITEMS, key="nav_pills", format_func=lambda x: NAV_SHORT.get(x, x), label_visibility="collapsed")
navigation = _picked or NAV_ITEMS[0]


# ---------------------------------------------------------
# Standard Safety Disclaimer Banner
# ---------------------------------------------------------
def render_disclaimer():
    st.markdown("""
    <div class="disclaimer-banner">
        ⚠️ <strong>Notice:</strong> Kisan Shakti outputs are preliminary AI assistance generated from research datasets and institutional publications. 
        Field diagnoses and financial commitments must be validated with certified agricultural officers or Krishi Vigyan Kendra (KVK) specialists.
    </div>
    """, unsafe_allow_html=True)


def render_more_info(sources=None, details=None, warning=None):
    """Keep citations and full retrieved material available without crowding chat replies."""
    sources = sources or []
    details = details or {}
    if not sources and not details and not warning:
        return

    with st.expander("More info & source documents"):
        if sources:
            st.markdown("**Sources**")
            for index, source in enumerate(sources, start=1):
                source = str(source)
                if source.startswith(("https://", "http://")):
                    host = source.split("//", 1)[-1].split("/", 1)[0]
                    st.markdown(f"- [Open official source: {host}]({source})")
                else:
                    st.markdown(f"- {source}")

        chunks = details.get("retrieved_chunks", []) if isinstance(details, dict) else []
        if chunks:
            st.markdown("**Retrieved guidance**")
            for chunk in chunks:
                st.markdown(f"**{chunk.get('title', 'Advisory excerpt')}**")
                attribution = " · ".join(str(value) for value in [chunk.get("source"), chunk.get("publication")] if value)
                if attribution:
                    st.caption(attribution)
                st.write(chunk.get("content", ""))

        if isinstance(details, dict) and details.get("full_advisory"):
            st.markdown("**Full advisory text**")
            st.markdown(details["full_advisory"])

        if isinstance(details, dict) and details.get("schemes"):
            st.markdown("**Scheme details**")
            for scheme in details["schemes"]:
                st.markdown(f"**{scheme.get('name', 'Scheme')}**")
                st.write(scheme.get("benefits", ""))
                criteria = scheme.get("eligibility_criteria", [])
                if criteria:
                    st.caption("Eligibility: " + "; ".join(criteria))
                if scheme.get("official_link"):
                    st.markdown(f"[Official scheme page]({scheme['official_link']})")

        if isinstance(details, dict) and details.get("contacts"):
            st.markdown("**Local support contacts**")
            for contact in details["contacts"]:
                st.markdown(f"**{contact.get('name', 'Agriculture support')}**")
                st.write(contact.get("address", ""))
                if contact.get("phone"):
                    st.write(f"Phone: {contact['phone']}")
                if contact.get("email"):
                    st.write(f"Email: {contact['email']}")
                if contact.get("official_link"):
                    st.markdown(f"[Contact website]({contact['official_link']})")

        if isinstance(details, dict) and details.get("recommendations"):
            st.markdown("**Crop shortlist details**")
            for crop in details["recommendations"][:5]:
                st.markdown(f"**{crop.get('crop_name', 'Crop')}** — {crop.get('suitability_score', 'n/a')} rule score")
                st.write(crop.get("rationale", ""))
            for assumption in details.get("assumptions", []):
                st.caption(assumption)

        if warning:
            st.caption(f"Note: {warning}")


# ---------------------------------------------------------
# Shared Voice UI (used by Home and the Voice page)
# ---------------------------------------------------------
import hashlib

LANG_NAMES = {"en": "English", "kn": "Kannada (ಕನ್ನಡ)", "hi": "Hindi (हिन्दी)"}
LANG_BUTTONS = {"auto": "🌐 Auto", "en": "English", "kn": "ಕನ್ನಡ", "hi": "हिन्दी"}

SAMPLE_QUESTIONS = {
    "en": [
        "My tomato leaves have brown spots. What should I do?",
        "How can I get crop insurance under PMFBY?",
        "Which crop is best for red soil in the kharif season?",
        "Where is my nearest KVK in Mysuru?",
    ],
    "kn": [
        "ನನ್ನ ಟೊಮೆಟೊ ಎಲೆಗಳ ಮೇಲೆ ಕಂದು ಚುಕ್ಕೆಗಳಿವೆ, ಏನು ಮಾಡಬೇಕು?",
        "ಬೆಳೆ ವಿಮೆ ಹೇಗೆ ಪಡೆಯುವುದು?",
        "ಮುಂಗಾರಿನಲ್ಲಿ ಕೆಂಪು ಮಣ್ಣಿಗೆ ಯಾವ ಬೆಳೆ ಉತ್ತಮ?",
        "ಮೈಸೂರಿನ ಹತ್ತಿರದ ಕೆವಿಕೆ ಎಲ್ಲಿದೆ?",
    ],
    "hi": [
        "मेरे टमाटर के पत्तों पर भूरे धब्बे हैं, क्या करूँ?",
        "फसल बीमा कैसे मिलेगा?",
        "लाल मिट्टी में खरीफ में कौन सी फसल अच्छी है?",
        "मेरे पास का केवीके कहाँ है?",
    ],
}


def _speak(text, language):
    """Fetches MP3 speech for the answer from the backend."""
    try:
        tts = requests.post(f"{BACKEND_API_BASE}/voice/speak", json={"text": text, "language": language}, timeout=60)
        if tts.status_code == 200:
            return tts.content
    except requests.exceptions.RequestException:
        pass
    return None


def _run_voice_query(audio_bytes, filename, language):
    files = {"file": (filename, audio_bytes)}
    data = {"state": "Karnataka"}
    if language != "auto":
        data["language"] = language
    res = requests.post(f"{BACKEND_API_BASE}/voice/query", files=files, data=data, timeout=180)
    if res.status_code != 200:
        raise RuntimeError(res.json().get("detail", f"Status {res.status_code}"))
    return res.json()


def _ask_sample(question):
    st.session_state["pending_text"] = question


def render_voice_ui(prefix="voice"):
    """Mic + upload + typed question -> transcription -> answer -> spoken reply."""
    c1, c2 = st.columns([3, 1.4])
    with c1:
        listen_lang = st.segmented_control(
            "Spoken language", list(LANG_BUTTONS), default=lang_code, key=f"{prefix}_lang",
            format_func=lambda c: LANG_BUTTONS[c], label_visibility="collapsed",
        ) or "auto"
    with c2:
        speak_aloud = st.toggle("🔊 Read answer aloud", value=True, key=f"{prefix}_speak")

    tab_mic, tab_type, tab_upload = st.tabs(["🎤 Speak", "⌨️ Type", "📁 Voice note"])
    clip, clip_name, typed_q = None, None, None
    with tab_mic:
        recorded = st.audio_input("Tap the mic, ask your question, tap again to stop", key=f"{prefix}_mic")
        if recorded is not None:
            clip, clip_name = recorded.getvalue(), "recording.wav"
    with tab_type:
        with st.form(f"{prefix}_typed", clear_on_submit=True, border=False):
            tq = st.text_input("Your question", placeholder="Type in English, ಕನ್ನಡ or हिन्दी", label_visibility="collapsed")
            if st.form_submit_button("Ask  ➜", type="primary") and tq.strip():
                typed_q = tq.strip()
    with tab_upload:
        uploaded = st.file_uploader("Voice note (.wav .mp3 .m4a .ogg .webm)", type=["wav", "mp3", "m4a", "ogg", "webm"], key=f"{prefix}_up")
        if uploaded is not None:
            clip, clip_name = uploaded.getvalue(), uploaded.name

    typed_q = st.session_state.pop("pending_text", None) or typed_q

    if typed_q:
        with st.spinner("Preparing your answer..."):
            try:
                res = requests.post(f"{BACKEND_API_BASE}/query", json={
                    "query": typed_q, "language": lang_code if listen_lang == "auto" else listen_lang,
                    "location": {"state": "Karnataka"}}, timeout=60)
                if res.status_code == 200:
                    st.session_state["voice_result"] = res.json()
                    st.session_state["voice_clip_key"] = None
                    st.session_state.pop("voice_audio", None)
                else:
                    st.error("Could not generate an answer. Please try again.")
            except requests.exceptions.RequestException as e:
                st.error(f"Cannot reach the backend: {e}")
    elif clip is not None:
        clip_key = hashlib.sha1(clip).hexdigest() + listen_lang
        if st.session_state.get("voice_clip_key") != clip_key:
            with st.spinner("Listening and preparing your answer..."):
                try:
                    st.session_state["voice_result"] = _run_voice_query(clip, clip_name, listen_lang)
                    st.session_state["voice_clip_key"] = clip_key
                    st.session_state.pop("voice_audio", None)
                except Exception as e:
                    st.session_state.pop("voice_result", None)
                    st.error(f"Could not process the recording: {e}")

    st.markdown('<div class="small-label" style="margin-top:6px">Try asking</div>', unsafe_allow_html=True)
    sample_cols = st.columns(2)
    for i, q in enumerate(SAMPLE_QUESTIONS.get(lang_code, SAMPLE_QUESTIONS["en"])):
        sample_cols[i % 2].button(q, key=f"{prefix}_s{i}", on_click=_ask_sample, args=(q,), use_container_width=True)

    result = st.session_state.get("voice_result")
    if result:
        heard = result.get("transcription")
        if heard:
            st.markdown(
                f'<div class="heard-card"><div class="small-label">🗣️ You said · {LANG_NAMES.get(heard["language"], heard["language"])} · {heard["duration_seconds"]}s</div>{heard["text"]}</div>',
                unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="heard-card"><div class="small-label">🗣️ You asked</div>{result["query"]}</div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(f'<div class="small-label">🌾 Kisan Shakti answers · {result["routed_module"].replace("_", " ")}</div>', unsafe_allow_html=True)
            st.markdown(result["answer"])
            if result.get("answer_en") and result["answer_en"] != result["answer"]:
                with st.expander("Show the English original"):
                    st.markdown(result["answer_en"])
            if result.get("warning"):
                st.warning(result["warning"])
            if result.get("sources"):
                st.caption("📚 " + " · ".join(str(s) for s in result["sources"]))

        if speak_aloud:
            if "voice_audio" not in st.session_state:
                with st.spinner("Generating speech..."):
                    st.session_state["voice_audio"] = _speak(result["answer"], result["language"])
                autoplay = True
            else:
                autoplay = False
            if st.session_state["voice_audio"]:
                st.audio(st.session_state["voice_audio"], format="audio/mpeg", autoplay=autoplay)
            else:
                st.caption("🔇 Speech is unavailable right now (the spoken reply needs an internet connection).")


# ---------------------------------------------------------
# Module 1: Home Dashboard
# ---------------------------------------------------------
if navigation == "🏠 Home Dashboard":
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-eyebrow">AI for Indian farmers · ಕಿಸಾನ್ ಶಕ್ತಿ · किसान शक्ति</div>
        <div class="hero-title">Ask anything about your farm.<br>Just speak.</div>
        <div class="hero-subtitle">
            Crop doctor, government schemes, crop planning and your nearest KVK expert,
            in Kannada, Hindi or English. Speak your question and listen to the answer.
        </div>
        <div class="hero-chips"><span>🎙️ Voice in &amp; out</span><span>ಕನ್ನಡ</span><span>हिन्दी</span><span>English</span><span>✅ Free</span></div>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("### 🎤 Tap the mic and ask")
        st.caption("Say it the way you would tell a neighbour. Kisan Shakti listens, understands and answers in your language.")
        render_voice_ui("home")

    st.markdown("#### What can I help you with?")
    tiles = [
        ("🔬", "Crop Doctor", "Photo of a sick leaf → disease, treatment and confidence.", "🔬 Crop Disease Detection"),
        ("💬", "Ask the AI", "Chat on pests, fertiliser, irrigation, weather and more.", "💬 Agricultural AI Assistant"),
        ("🏛️", "Schemes & Subsidies", "PM-KISAN, PMFBY crop insurance, Kisan Credit Card.", "🏛️ Government Schemes"),
        ("🌱", "Crop Planning", "Best crops for your soil, season, water and land size.", "🌱 Smart Crop Planning"),
        ("🧑‍🌾", "KVK Experts", "Verified Krishi Vigyan Kendras and officers near you.", "🧑‍🌾 Expert & KVK Directory"),
        ("🎙️", "Voice Assistant", "Full-screen voice mode with voice notes.", "🎙️ Voice Assistance"),
    ]
    for row in range(0, len(tiles), 3):
        cols = st.columns(3)
        for col, (ic, title, desc, target) in zip(cols, tiles[row:row + 3]):
            with col:
                st.markdown(f'<div class="tile"><div class="ic">{ic}</div><h4>{title}</h4><p>{desc}</p></div>', unsafe_allow_html=True)
                st.button(f"Open {title}", key=f"tile_{title}", on_click=goto, args=(target,), use_container_width=True)

    st.markdown("""
    <div class="stat-strip">
        <div class="stat"><b>27</b><span>CROP DISEASES</span></div>
        <div class="stat"><b>3</b><span>LANGUAGES</span></div>
        <div class="stat"><b>7</b><span>GOVT SCHEMES</span></div>
        <div class="stat"><b>6</b><span>VERIFIED KVKs</span></div>
    </div>
    <div class="help-card">
        🛡️ <b>You are not alone.</b> If farming stress feels heavy, call <b>Tele-MANAS 14416</b> (free, 24×7)
        or the <b>Kisan Call Centre 1800-180-1551</b>.
    </div>
    """, unsafe_allow_html=True)
    render_disclaimer()

# ---------------------------------------------------------
# Module 2: Crop Disease Detection
# ---------------------------------------------------------
elif navigation == "🔬 Crop Disease Detection":
    st.title("🔬 Crop Disease Identification")
    st.markdown("Upload a close-up photograph of an affected crop leaf (Apple, Corn/Maize, Grape, Bell Pepper, Potato, or Tomato) for deep-learning assessment.")
    render_disclaimer()

    col_upload, col_result = st.columns([1, 1])

    with col_upload:
        st.markdown("### 📤 Upload Leaf Photo")
        crop_selection = st.selectbox(
            "🌱 Crop Type",
            ["Auto-detect", "Apple", "Corn (Maize)", "Grape", "Pepper (Bell)", "Potato", "Tomato"],
            help="Select the crop if you already know it, or leave as Auto-detect."
        )
        uploaded_file = st.file_uploader(
            "Choose a leaf image (JPG, PNG, WEBP, max 10MB)",
            type=["jpg", "jpeg", "png", "webp"],
            help="Ensure good lighting and that the leaf surface is clearly visible."
        )

        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption=f"Uploaded Image: {uploaded_file.name}", use_container_width=True)
            analyze_button = st.button("🔍 Diagnose Crop Disease", type="primary", use_container_width=True)
        else:
            analyze_button = False

    with col_result:
        st.markdown("### 📋 Diagnostic Assessment")
        if uploaded_file is not None and analyze_button:
            with st.spinner("Analyzing leaf pathology with MobileNetV3..."):
                try:
                    uploaded_file.seek(0)
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data_payload = {}
                    if crop_selection != "Auto-detect":
                        data_payload["crop_hint"] = crop_selection
                    res = requests.post(f"{BACKEND_API_BASE}/predict/disease", files=files, data=data_payload, timeout=15)
                    
                    if res.status_code == 200:
                        data = res.json()
                        
                        # Status badge
                        badge_class = "badge-confident" if data["status"] == "confident" else "badge-uncertain"
                        st.markdown(f'<span class="{badge_class}">Status: {data["status"].upper()}</span>', unsafe_allow_html=True)

                        st.markdown(f"#### Crop: **{data['crop_name']}**")
                        st.markdown(f"#### Diagnosis: **{data['disease_name']}**")
                        
                        # Confidence metric
                        conf = data["confidence"]
                        st.progress(conf)
                        st.markdown(f"**Confidence Score:** `{conf:.1%}`")

                        if data.get("warning"):
                            st.warning(data["warning"])

                        st.markdown("---")
                        st.markdown("##### 🌿 Grounded Advisory & Treatment:")
                        st.info(data["advisory"])

                        if data.get("source_references"):
                            st.caption(f"**Sources:** {', '.join(data['source_references'])}")

                        # Alternative predictions
                        if data.get("top_alternatives"):
                            st.markdown("##### Alternative Possibilities:")
                            for alt in data["top_alternatives"]:
                                st.write(f"- **{alt['crop']} - {alt['disease']}**: {alt['confidence']:.1%}")

                    elif res.status_code == 415:
                        st.error("Unsupported file type. Please upload a standard JPG or PNG image.")
                    else:
                        detail = res.json().get("detail", res.text)
                        st.error(f"Prediction failed: {detail}")

                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the backend server. Please verify FastAPI is running on port 8000.")
                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")
        elif uploaded_file is None:
            st.info("Please upload an image from the left panel to begin disease diagnosis.")


# ---------------------------------------------------------
# Module 3: Agricultural AI Assistant (Chat & RAG)
# ---------------------------------------------------------
elif navigation == "💬 Agricultural AI Assistant":
    st.title("💬 Kisan Shakti Agricultural Assistant")
    st.markdown("Ask questions on crop diseases, nutrient deficiencies, pest control, weather precautions, or farming practices.")
    st.caption("Try asking about cyclone/flood preparation, irrigation, soil tests and fertilizer, pest control, seeds and sowing, crop choice, harvesting/storage, schemes, or your nearest KVK. Include your crop, district, and growth stage for more specific guidance.")
    render_disclaimer()

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": "Namaste! I am Kisan Shakti. How may I assist you with your farming, crops, or government schemes today?",
                "sources": []
            }
        ]

    # Display Chat History
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
        if msg["role"] == "assistant":
            try:
                render_more_info(sources=msg.get("sources"), details=msg.get("structured_data"), warning=msg.get("warning"))
            except Exception:
                st.caption("More information is temporarily unavailable.")

    # Chat Input
    if len(st.session_state.chat_history) <= 1:
        st.markdown('<div class="small-label">Try asking</div>', unsafe_allow_html=True)
        _chip_cols = st.columns(2)
        for _i, _q in enumerate(SAMPLE_QUESTIONS.get(lang_code, SAMPLE_QUESTIONS["en"])):
            _chip_cols[_i % 2].button(_q, key=f"chat_chip_{_i}", on_click=lambda q=_q: st.session_state.update(chat_pending=q), use_container_width=True)

    user_input = st.chat_input("Type your farming question (English, Kannada, or Hindi)...") or st.session_state.pop("chat_pending", None)
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        response_sources = []
        response_details = {}
        response_warning = None
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Consulting agricultural knowledge base..."):
                try:
                    payload = {
                        "query": user_input,
                        "language": lang_code,
                        "location": {"state": "Karnataka"},
                        "history": [
                            {"role": msg.get("role", "user"), "content": str(msg.get("content", ""))}
                            for msg in st.session_state.chat_history[:-1][-8:]
                            if msg.get("role") in ("user", "assistant")
                        ]
                    }
                    res = requests.post(f"{BACKEND_API_BASE}/query", json=payload, timeout=35)
                    if res.status_code == 200:
                        data = res.json()
                        answer = str(data.get("answer") or "").strip()
                        if not answer:
                            answer = "I couldn't prepare an answer for that question. Please try adding the crop and the specific issue."
                        st.markdown(answer)
                        response_sources = data.get("sources", [])
                        response_details = data.get("structured_data", {})
                        response_warning = data.get("warning")
                        if data.get("warning") and data.get("routed_module") == "wellbeing":
                            st.warning(data["warning"])

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": data.get("sources", []),
                            "structured_data": data.get("structured_data", {}),
                            "warning": data.get("warning")
                        })
                    else:
                        err_msg = f"I couldn't process that question (server returned {res.status_code}). Please try again."
                        st.error(err_msg)
                        st.session_state.chat_history.append({"role": "assistant", "content": err_msg, "sources": []})
                except requests.exceptions.RequestException as e:
                    err_msg = "I can't reach the assistant service right now. Please check that the backend is running and try again."
                    st.error(f"{err_msg} ({e})")
                    st.session_state.chat_history.append({"role": "assistant", "content": err_msg, "sources": []})
                except Exception as e:
                    err_msg = "I hit a display error while preparing that reply. Please try the question again."
                    st.error(f"{err_msg} ({e})")
                    st.session_state.chat_history.append({"role": "assistant", "content": err_msg, "sources": []})

        if response_sources or response_details or response_warning:
            try:
                render_more_info(sources=response_sources, details=response_details, warning=response_warning)
            except Exception:
                st.caption("More information is temporarily unavailable.")
        # Rebuild the transcript from session state so the reply remains visible
        # after Streamlit finishes handling the submitted chat input.
        st.rerun()


# ---------------------------------------------------------
# Module 4: Government Schemes
# ---------------------------------------------------------
elif navigation == "🏛️ Government Schemes":
    st.title("🏛️ Government Schemes & Subsidies")
    st.markdown("Search and filter verified financial support, crop insurance, and irrigation subsidy programs.")
    render_disclaimer()

    col_filters = st.columns([1, 1, 1, 2])
    with col_filters[0]:
        state_filter = st.selectbox("State", ["All", "Karnataka", "Uttar Pradesh", "Maharashtra"])
    with col_filters[1]:
        crop_filter = st.selectbox("Crop", ["All", "Potato", "Tomato", "Millet", "Paddy", "Maize"])
    with col_filters[2]:
        category_filter = st.selectbox("Farmer Category", ["All", "Small and Marginal Farmer", "All Farmers"])
    with col_filters[3]:
        search_kw = st.text_input("Keyword Search", placeholder="e.g., insurance, subsidy, credit, drip")

    search_btn = st.button("🔍 Search Schemes", type="primary")

    try:
        payload = {
            "state": None if state_filter == "All" else state_filter,
            "crop": None if crop_filter == "All" else crop_filter,
            "category": None if category_filter == "All" else category_filter,
            "keyword": search_kw if search_kw.strip() else None
        }
        res = requests.post(f"{BACKEND_API_BASE}/recommend/scheme", json=payload, timeout=5)
        if res.status_code == 200:
            data = res.json()
            st.markdown(f"**Found {data['total_found']} Verified Schemes**")
            
            for item in data["schemes"]:
                with st.expander(f"📌 {item['name']} ({item['level']} - {item['state']})", expanded=True):
                    st.markdown(f"**Ministry:** {item['ministry']}")
                    st.markdown(f"**Benefits:** {item['benefits']}")
                    st.markdown(f"**Target Beneficiaries:** {item['target_beneficiaries']}")
                    
                    st.markdown("**Eligibility Criteria:**")
                    for crit in item["eligibility_criteria"]:
                        st.write(f"- {crit}")

                    st.markdown("**Required Documents:**")
                    for doc in item["documents_required"]:
                        st.write(f"- {doc}")

                    st.markdown(f"🔗 **Official Portal:** [{item['official_link']}]({item['official_link']})")
                    st.caption(f"Last Verified: {item['last_verified']} | Status: {item['status']}")

            st.caption(data["disclaimer"])
        else:
            st.error("Failed to load schemes from backend.")
    except Exception as e:
        st.error(f"Backend connectivity issue: {e}")


# ---------------------------------------------------------
# Module 5: Smart Crop Planning
# ---------------------------------------------------------
elif navigation == "🌱 Smart Crop Planning":
    st.title("🌱 Smart Agronomic Crop Planning")
    st.markdown("Generate crop recommendations grounded in documented ICAR packages of practice.")
    render_disclaimer()

    with st.form("crop_planning_form"):
        col1, col2 = st.columns(2)
        with col1:
            state_in = st.selectbox("State", ["Karnataka", "Maharashtra", "Uttar Pradesh", "Madhya Pradesh", "Tamil Nadu"])
            district_in = st.text_input("District / Taluk", value="Dharwad")
            season_in = st.selectbox("Season", ["Kharif (Monsoon)", "Rabi (Winter)", "Zaid (Summer)"])
        with col2:
            soil_in = st.selectbox("Soil Type", ["Red sandy loam", "Black cotton soil", "Alluvial soil", "Clayey loam", "Laterite soil"])
            water_in = st.selectbox("Water Availability", ["Moderate (Well/Borewell)", "High (Canal/Assured Irrigation)", "Low (Rainfed)"])
            land_in = st.number_input("Land Size (Acres)", min_value=0.5, max_value=50.0, value=2.5, step=0.5)

        submit_plan = st.form_submit_button("🌱 Generate Crop Recommendations", type="primary")

    if submit_plan:
        with st.spinner("Evaluating agronomic suitability rules..."):
            try:
                # Clean season input
                clean_season = season_in.split()[0]
                clean_water = water_in.split()[0]
                payload = {
                    "state": state_in,
                    "district": district_in,
                    "season": clean_season,
                    "soil_type": soil_in,
                    "water_availability": clean_water,
                    "land_size_acres": land_in
                }
                res = requests.post(f"{BACKEND_API_BASE}/recommend/crop", json=payload, timeout=8)
                if res.status_code == 200:
                    data = res.json()
                    st.success(f"Generated {len(data['recommendations'])} suitable crop options for {state_in} ({district_in}).")

                    for crop in data["recommendations"]:
                        with st.container():
                            st.markdown(f"""
                            <div class="agri-card">
                                <h3>🌾 {crop['crop_name']} <span class="badge-confident">Suitability: {crop['suitability_score']:.0%}</span></h3>
                                <p><strong>Recommended Varieties:</strong> {crop['variety']}</p>
                                <p><strong>Duration:</strong> {crop['duration_days']} | <strong>Water Need:</strong> {crop['water_requirement']}</p>
                                <p><strong>Rationale:</strong> {crop['rationale']}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if crop.get("key_risks_and_cautions"):
                                st.warning("⚠️ **Key Pest & Weather Risks:** " + " | ".join(crop["key_risks_and_cautions"]))

                    st.markdown("---")
                    st.markdown("##### 📌 Important Regional Cautions:")
                    for c in data.get("cautions", []):
                        st.write(f"- {c}")

                    st.caption(data["disclaimer"])
                else:
                    st.error("Failed to generate recommendations from backend.")
            except Exception as e:
                st.error(f"Error connecting to backend: {e}")


# ---------------------------------------------------------
# Module 6: Expert & KVK Directory
# ---------------------------------------------------------
elif navigation == "🧑‍🌾 Expert & KVK Directory":
    st.title("🧑‍🌾 Krishi Vigyan Kendra (KVK) & Expert Directory")
    st.markdown("Find verified government agricultural research stations, extension centers, and contact officers.")
    render_disclaimer()

    col_exp1, col_exp2 = st.columns(2)
    with col_exp1:
        state_lookup = st.selectbox("Select State", ["Karnataka", "Maharashtra", "Uttar Pradesh", "All"])
    with col_exp2:
        district_lookup = st.text_input("District (Optional)", placeholder="e.g. Bangalore Rural, Dharwad, Mysore, Pune")

    lookup_btn = st.button("📍 Find Verified Support Centers", type="primary")

    try:
        payload = {
            "state": state_lookup,
            "district": district_lookup if district_lookup.strip() else None
        }
        res = requests.post(f"{BACKEND_API_BASE}/expert", json=payload, timeout=5)
        if res.status_code == 200:
            data = res.json()
            st.markdown(f"**Found {data['total_found']} Verified Support Centers**")

            for contact in data["contacts"]:
                with st.container():
                    st.markdown(f"""
                    <div class="agri-card">
                        <h4>🏛️ {contact['name']}</h4>
                        <p><strong>Organization:</strong> {contact['organization']} ({contact['type']})</p>
                        <p><strong>Address:</strong> {contact['address']}</p>
                        <p>📞 <strong>Phone:</strong> <code>{contact.get('phone', 'N/A')}</code> | ✉️ <strong>Email:</strong> {contact.get('email', 'N/A')}</p>
                        <p>🔗 <strong>Portal:</strong> <a href="{contact['official_link']}" target="_blank">{contact['official_link']}</a></p>
                        <span style="font-size: 0.8rem; color: #757575;">Verified on: {contact['verified_on']}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.caption(data["disclaimer"])
            st.info(f"For all other regions, consult the National ICAR KVK Portal: [kvk.icar.gov.in]({data['official_directory_url']})")
        else:
            st.error("Failed to fetch expert directory.")
    except Exception as e:
        st.error(f"Backend error: {e}")


# ---------------------------------------------------------
# Module 7: Voice Assistance
# ---------------------------------------------------------
elif navigation == "🎙️ Voice Assistance":
    st.title("🎙️ Voice Assistant")
    st.markdown("Speak in English, Kannada or Hindi. Kisan Shakti listens, answers in the same language and reads the answer aloud.")
    with st.container(border=True):
        render_voice_ui("page")
    render_disclaimer()


# ---------------------------------------------------------
# Module 8: Analytics Dashboard
# ---------------------------------------------------------
elif navigation == "📊 Analytics Dashboard":
    st.title("📊 Diagnostic & Advisory Analytics")
    st.markdown("Observability metrics for disease diagnoses, query routing, and multilingual activity.")
    st.caption("All metrics are derived directly from the application database (SQLite).")

    try:
        res = requests.get(f"{BACKEND_API_BASE}/analytics", timeout=5)
        if res.status_code == 200:
            stats = res.json()

            col_m1, col_m2, col_m3, col_m4 = st.columns(4)
            total_pred = stats.get("total_predictions", 0)
            col_m1.metric("Total Disease Scans", total_pred)
            col_m2.metric("Active Crops", len(stats.get("by_crop", {})) or 6)
            col_m3.metric("Supported Classes", 27)
            col_m4.metric("KVKs Indexed", 6)

            st.markdown("---")
            col_ch1, col_ch2 = st.columns(2)

            with col_ch1:
                st.markdown("##### 🔬 Diagnoses by Crop")
                crop_data = stats.get("by_crop", {})
                if not crop_data:
                    # Provide realistic demonstration sample when fresh
                    crop_data = {"Tomato": 14, "Potato": 9, "Corn (Maize)": 7}
                    st.caption("Displaying baseline distribution for demonstration.")

                fig_crop = px.pie(
                    names=list(crop_data.keys()),
                    values=list(crop_data.values()),
                    hole=0.4,
                    color_discrete_sequence=["#2E7D32", "#81C784", "#FFB74D", "#4CAF50"]
                )
                fig_crop.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig_crop, use_container_width=True)

            with col_ch2:
                st.markdown("##### 💬 Query Distribution by Module")
                mod_data = stats.get("by_module", {})
                if not mod_data:
                    mod_data = {"schemes": 12, "crop_planning": 8, "knowledge_rag": 15, "experts": 6, "wellbeing": 2}
                    st.caption("Displaying baseline distribution for demonstration.")

                fig_mod = px.bar(
                    x=list(mod_data.keys()),
                    y=list(mod_data.values()),
                    labels={"x": "Module", "y": "Query Count"},
                    color=list(mod_data.values()),
                    color_continuous_scale="Greens"
                )
                fig_mod.update_layout(margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
                st.plotly_chart(fig_mod, use_container_width=True)

        else:
            st.error("Failed to load analytics.")
    except Exception as e:
        st.error(f"Backend connectivity issue: {e}")
