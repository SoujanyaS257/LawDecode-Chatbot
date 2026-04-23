"""
⚖️ LawDecode AI — Main Application
Fixes:
  1. Proper markdown rendering in AI responses
  2. Input field auto-clears after sending message
"""

import streamlit as st
import time
import os
from datetime import datetime
from dotenv import load_dotenv

from utils.llm import (
    generate_response,
    check_api_connection,
    get_available_models,
    get_default_model,
    DEFAULT_MODEL,
)
from utils.pdf_reader import (
    extract_text_from_pdf,
    validate_pdf,
    get_pdf_preview,
)
from utils.prompts import (
    SYSTEM_PROMPT,
    DEMO_QUERIES,
    detect_intent,
    get_document_type,
    get_question_prompt,
    get_term_explanation_prompt,
    get_pdf_analysis_prompt,
    get_document_generation_prompt,
)

load_dotenv()

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="LawDecode AI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg,#0a0a1a 0%,#0d1b2a 50%,#0a1628 100%);
}

#MainMenu, footer, header, .stDeployButton {
    visibility: hidden;
    display: none;
}

/* ── Header ── */
.main-header {
    background: linear-gradient(135deg,#1a1a2e,#16213e,#0f3460);
    border: 1px solid rgba(99,102,241,.3);
    border-radius: 20px;
    padding: 30px 40px;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 20px 60px rgba(99,102,241,.15);
}
.main-title {
    font-size: 2.8em;
    font-weight: 700;
    background: linear-gradient(135deg,#818cf8,#a78bfa,#60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.main-subtitle { color:#94a3b8; font-size:1.05em; margin-top:8px; }
.version-badge {
    display: inline-block;
    background: rgba(99,102,241,.2);
    border: 1px solid rgba(99,102,241,.4);
    color: #818cf8;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: .8em;
    margin: 4px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0d1117,#0d1b2a) !important;
    border-right: 1px solid rgba(99,102,241,.2);
}

/* ── Divider ── */
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg,transparent,rgba(99,102,241,.4),transparent);
    margin: 18px 0;
    border: none;
}

/* ── Section header ── */
.section-header {
    background: linear-gradient(135deg,#1e293b,#1a2744);
    border-left: 4px solid #6366f1;
    border-radius: 0 12px 12px 0;
    padding: 14px 20px;
    margin-bottom: 20px;
    color: #e2e8f0;
    font-weight: 600;
    font-size: 1.1em;
}

/* ── User chat bubble ── */
.user-bubble-wrap {
    display: flex;
    justify-content: flex-end;
    align-items: flex-end;
    gap: 10px;
    margin: 14px 0;
}
.user-bubble {
    background: linear-gradient(135deg,#4f46e5,#6366f1);
    color: #fff;
    padding: 14px 18px;
    border-radius: 18px 18px 4px 18px;
    max-width: 78%;
    box-shadow: 0 4px 15px rgba(99,102,241,.3);
    font-size: .95em;
    line-height: 1.6;
    word-wrap: break-word;
}
.user-avatar {
    width: 34px; height: 34px;
    background: linear-gradient(135deg,#4f46e5,#818cf8);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; flex-shrink: 0;
}
.msg-time {
    font-size: .72em;
    color: rgba(148,163,184,.5);
    margin-top: 4px;
}

/* ── AI bubble header ── */
.ai-bubble-header {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    margin: 14px 0 4px 0;
}
.ai-avatar {
    width: 34px; height: 34px;
    background: linear-gradient(135deg,#1e293b,#0f3460);
    border: 2px solid rgba(99,102,241,.5);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; flex-shrink: 0;
    margin-top: 2px;
}
.ai-label {
    color: #64748b;
    font-size: .74em;
    margin-bottom: 6px;
    font-weight: 500;
}

/* ── AI response container ── */
.ai-response-box {
    background: linear-gradient(135deg,#1e293b,#1a2744);
    border: 1px solid rgba(99,102,241,.2);
    border-radius: 4px 18px 18px 18px;
    padding: 18px 22px;
    margin-left: 44px;          /* aligns under the avatar */
    box-shadow: 0 4px 15px rgba(0,0,0,.3);
    color: #e2e8f0;
    font-size: .95em;
    line-height: 1.75;
}

/* markdown inside AI box */
.ai-response-box h1,
.ai-response-box h2,
.ai-response-box h3,
.ai-response-box h4 {
    color: #a5b4fc;
    margin-top: 16px;
    margin-bottom: 6px;
}
.ai-response-box strong { color: #c7d2fe; }
.ai-response-box ul,
.ai-response-box ol   { padding-left: 20px; margin: 8px 0; }
.ai-response-box li   { margin-bottom: 5px; }
.ai-response-box p    { margin: 6px 0; }
.ai-response-box code {
    background: rgba(99,102,241,.15);
    padding: 2px 6px;
    border-radius: 4px;
    font-size: .88em;
}
.ai-response-box blockquote {
    border-left: 3px solid #6366f1;
    padding-left: 12px;
    color: #94a3b8;
    margin: 8px 0;
}

/* ── Status ── */
.status-online {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(34,197,94,.1);
    border: 1px solid rgba(34,197,94,.3);
    color: #4ade80;
    padding: 4px 12px; border-radius: 20px; font-size: .8em;
}
.status-dot {
    width: 8px; height: 8px;
    background: #4ade80; border-radius: 50%;
    animation: blink 1.5s infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.3} }

/* ── Buttons ── */
.stButton>button {
    background: linear-gradient(135deg,#4f46e5,#6366f1) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    transition: all .2s !important;
}
.stButton>button:hover {
    background: linear-gradient(135deg,#4338ca,#4f46e5) !important;
    transform: translateY(-1px) !important;
}

/* ── Inputs ── */
.stTextArea>div>div>textarea,
.stTextInput>div>div>input {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,.3) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
.stSelectbox>div>div {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,.3) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
.stFileUploader>div {
    background: rgba(30,41,59,.6) !important;
    border: 2px dashed rgba(99,102,241,.4) !important;
    border-radius: 14px !important;
}

/* ── Info / warning / success boxes ── */
.info-box {
    background: rgba(59,130,246,.1);
    border: 1px solid rgba(59,130,246,.3);
    border-radius: 12px; padding: 14px 18px;
    color: #93c5fd; font-size: .9em; margin: 14px 0;
}
.warning-box {
    background: rgba(245,158,11,.1);
    border: 1px solid rgba(245,158,11,.3);
    border-radius: 12px; padding: 14px 18px;
    color: #fcd34d; font-size: .9em; margin: 14px 0;
}
.success-box {
    background: rgba(34,197,94,.1);
    border: 1px solid rgba(34,197,94,.3);
    border-radius: 12px; padding: 14px 18px;
    color: #4ade80; font-size: .9em; margin: 14px 0;
}
.error-box {
    background: rgba(239,68,68,.1);
    border: 1px solid rgba(239,68,68,.3);
    border-radius: 12px; padding: 14px 18px;
    color: #f87171; font-size: .9em; margin: 14px 0;
}

/* ── Feature cards ── */
.feature-card {
    background: linear-gradient(135deg,#1e293b,#1a2744);
    border: 1px solid rgba(99,102,241,.25);
    border-radius: 14px; padding: 18px; margin-bottom: 14px;
}
.feature-card-title { color: #818cf8; font-weight: 600; margin-bottom: 6px; }
.feature-card-desc  { color: #64748b; font-size: .87em; line-height: 1.5; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0d1b2a; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,.4); border-radius: 3px; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #1e293b; border-radius: 10px; padding: 4px; gap: 4px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#4f46e5,#6366f1) !important;
    color: #fff !important; border-radius: 7px;
}

/* ── Stat card ── */
.stat-card {
    background: linear-gradient(135deg,#1e293b,#1a2744);
    border: 1px solid rgba(99,102,241,.15);
    border-radius: 12px; padding: 12px; text-align: center;
}
.stat-icon  { font-size: 1.3em; }
.stat-value { color: #818cf8; font-weight: 700; font-size: 1.1em; }
.stat-label { color: #475569; font-size: .74em; margin-top: 2px; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================
def initialize_session_state():
    """Initialize every session variable with a safe default."""
    defaults = {
        "chat_history":   [],
        "active_section": "💬 Ask Legal Question",
        "pdf_text":       None,
        "pdf_metadata":   None,
        "pdf_filename":   None,
        "total_queries":  0,
        "session_start":  datetime.now(),
        "api_status":     None,
        "api_ok":         False,
        "demo_query":     None,
        "selected_model": DEFAULT_MODEL,
        # ✅ FIX 2: Counter used as widget key so textarea resets each time
        "input_counter":  0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def add_to_history(role: str, content: str):
    st.session_state.chat_history.append({
        "role":      role,
        "content":   content,
        "timestamp": datetime.now().strftime("%I:%M %p"),
    })


# ============================================================
# HEADER
# ============================================================
def render_header():
    st.markdown("""
    <div class="main-header">
        <div class="main-title">⚖️ LawDecode AI</div>
        <div class="main-subtitle">
            Your Intelligent Legal Assistant — Powered by Advanced AI
        </div>
        <div style="margin-top:14px;">
            <span class="version-badge">🤖 Groq LLM</span>
            <span class="version-badge">📚 Indian Law</span>
            <span class="version-badge">🔒 Private & Secure</span>
            <span class="version-badge">v1.0.0</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================
def render_sidebar():
    with st.sidebar:

        # Branding
        st.markdown("""
        <div style="text-align:center; padding:18px 0 10px;">
            <div style="font-size:2.8em;">⚖️</div>
            <div style="font-size:1.25em; font-weight:700;
                        background:linear-gradient(135deg,#818cf8,#60a5fa);
                        -webkit-background-clip:text;
                        -webkit-text-fill-color:transparent;
                        background-clip:text;">
                LawDecode AI
            </div>
            <div style="color:#475569; font-size:.78em; margin-top:4px;">
                Legal Intelligence Platform
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Connection badge
        if st.session_state.api_ok:
            st.markdown("""
            <div style="text-align:center; margin-bottom:8px;">
                <span class="status-online">
                    <span class="status-dot"></span>AI Online
                </span>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center; margin-bottom:8px;">
                <span style="background:rgba(239,68,68,.1);
                             border:1px solid rgba(239,68,68,.3);
                             color:#f87171; padding:4px 12px;
                             border-radius:20px; font-size:.8em;">
                    ⚠️ Offline
                </span>
            </div>""", unsafe_allow_html=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Model selector
        st.markdown("""
        <div style="color:#475569; font-size:.73em; font-weight:600;
                    letter-spacing:1px; text-transform:uppercase;
                    margin-bottom:6px;">🤖 AI Model</div>
        """, unsafe_allow_html=True)

        models      = get_available_models()
        model_names = list(models.keys())
        model_ids   = list(models.values())

        current_id = st.session_state.selected_model
        try:
            current_index = model_ids.index(current_id)
        except ValueError:
            current_index = 0

        chosen_name = st.selectbox(
            "model",
            options=model_names,
            index=current_index,
            label_visibility="collapsed",
            key="model_selectbox",
        )
        chosen_id = models[chosen_name]
        if st.session_state.selected_model != chosen_id:
            st.session_state.selected_model = chosen_id

        model_meta = {
            "llama-3.3-70b-versatile": ("Best for legal analysis", "#818cf8"),
            "llama-3.1-8b-instant":    ("Fastest responses",       "#4ade80"),
        }
        info_txt, info_col = model_meta.get(chosen_id, ("Active", "#818cf8"))
        st.markdown(f"""
        <div style="background:rgba(99,102,241,.08);
                    border:1px solid rgba(99,102,241,.2);
                    border-radius:8px; padding:7px 12px;
                    margin:6px 0 14px; font-size:.78em; color:{info_col};">
            ✦ {info_txt}
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Navigation
        st.markdown("""
        <div style="color:#475569; font-size:.73em; font-weight:600;
                    letter-spacing:1px; text-transform:uppercase;
                    margin-bottom:8px;">Navigation</div>
        """, unsafe_allow_html=True)

        nav_items = [
            ("💬", "Ask Legal Question", "Chat about any legal topic"),
            ("📄", "Upload PDF",         "Analyse legal documents"),
            ("📝", "Generate Document",  "Create legal templates"),
            ("📖", "Legal Terms",        "Explain legal terminology"),
        ]
        for icon, label, tip in nav_items:
            full   = f"{icon} {label}"
            active = st.session_state.active_section == full
            if st.button(
                full,
                key=f"nav_{label}",
                use_container_width=True,
                type="primary" if active else "secondary",
                help=tip,
            ):
                st.session_state.active_section = full
                st.rerun()

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Stats
        st.markdown("""
        <div style="color:#475569; font-size:.73em; font-weight:600;
                    letter-spacing:1px; text-transform:uppercase;
                    margin-bottom:8px;">Session Stats</div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        c1.metric("Queries",   st.session_state.total_queries)
        c2.metric("Responses", len([m for m in st.session_state.chat_history
                                    if m["role"] == "assistant"]))

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Demo queries
        st.markdown("""
        <div style="color:#475569; font-size:.73em; font-weight:600;
                    letter-spacing:1px; text-transform:uppercase;
                    margin-bottom:8px;">Try Demo Queries</div>
        """, unsafe_allow_html=True)

        for category, queries in DEMO_QUERIES.items():
            with st.expander(category, expanded=False):
                for q in queries:
                    short = q[:42] + ("…" if len(q) > 42 else "")
                    if st.button(
                        f"→ {short}",
                        key=f"demo_{q[:18]}",
                        use_container_width=True,
                        help=q,
                    ):
                        st.session_state.demo_query     = q
                        st.session_state.active_section = "💬 Ask Legal Question"
                        # ✅ bump counter so input widget resets
                        st.session_state.input_counter += 1
                        st.rerun()

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_history  = []
            st.session_state.total_queries = 0
            st.rerun()


# ============================================================
# STATS BAR
# ============================================================
def render_stats_bar():
    c1, c2, c3, c4 = st.columns(4)
    short_model = st.session_state.selected_model.split("-")[1].upper()
    items = [
        ("🔍", "Queries",    str(st.session_state.total_queries)),
        ("💬", "Messages",   str(len(st.session_state.chat_history))),
        ("📄", "PDF Loaded", "Yes" if st.session_state.pdf_text else "No"),
        ("🤖", "Model",      short_model),
    ]
    for col, (icon, label, val) in zip([c1, c2, c3, c4], items):
        col.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">{icon}</div>
            <div class="stat-value">{val}</div>
            <div class="stat-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# CHAT MESSAGE RENDERERS
# ============================================================
def render_user_message(content: str, ts: str):
    """Render a user chat bubble (right-aligned)."""
    st.markdown(f"""
    <div class="user-bubble-wrap">
        <div>
            <div class="user-bubble">{content}</div>
            <div class="msg-time" style="text-align:right;">{ts} · You</div>
        </div>
        <div class="user-avatar">👤</div>
    </div>
    """, unsafe_allow_html=True)


def render_ai_message(content: str, ts: str):
    """
    ✅ FIX 1: Render AI response with full markdown support.
    Avatar + label rendered via HTML, content via st.markdown()
    so headings, bold, lists all display correctly.
    """
    # Avatar row (HTML)
    st.markdown(f"""
    <div class="ai-bubble-header">
        <div class="ai-avatar">⚖️</div>
        <div class="ai-label">LawDecode AI · {ts}</div>
    </div>
    """, unsafe_allow_html=True)

    # Response box — use st.container + st.markdown for proper rendering
    with st.container():
        # Opening div for styling
        st.markdown('<div class="ai-response-box">', unsafe_allow_html=True)
        # ✅ Render markdown content (headings, bold, lists, etc.)
        st.markdown(content)
        # Closing div
        st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# CHAT INTERFACE
# ============================================================
def render_chat():
    st.markdown(
        '<div class="section-header">💬 Legal Q&amp;A Chat</div>',
        unsafe_allow_html=True,
    )

    

    # ── Render chat history ────────────────────────────────────────────
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            render_user_message(msg["content"], msg.get("timestamp", ""))
        else:
            render_ai_message(msg["content"], msg.get("timestamp", ""))

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # ── Input area ─────────────────────────────────────────────────────
    # ✅ FIX 2: Use input_counter as part of the widget key.
    #    When counter increments the widget is treated as a brand-new
    #    widget by Streamlit → value resets to "" automatically.
    counter = st.session_state.input_counter

    # Pre-fill from demo query (one-shot)
    demo_val = st.session_state.get("demo_query") or ""

    col_input, col_btn = st.columns([6, 1])

    with col_input:
        user_input = st.text_area(
            "Message",
            value=demo_val,
            placeholder="Ask a legal question… e.g. 'What are my rights if arrested?'",
            height=110,
            label_visibility="collapsed",
            key=f"chat_input_{counter}",   # ✅ key changes → widget resets
        )

    with col_btn:
        st.markdown("<div style='height:44px'></div>", unsafe_allow_html=True)
        send = st.button(
            "🚀 Send",
            use_container_width=True,
            key=f"send_btn_{counter}",
        )

    # Clear demo query after reading it
    if demo_val:
        st.session_state.demo_query = None

    # Process on Send
    if send and user_input and user_input.strip():
        # ✅ Bump counter BEFORE rerun so next render shows empty input
        st.session_state.input_counter += 1
        _process_chat(user_input.strip())


def _process_chat(user_input: str):
    """Generate AI response and update history."""
    add_to_history("user", user_input)
    st.session_state.total_queries += 1

    intent = detect_intent(user_input)

    # Build recent-history context string
    history_ctx = ""
    if len(st.session_state.chat_history) > 2:
        recent = st.session_state.chat_history[-4:-1]
        history_ctx = "\n".join(
            f"{m['role'].upper()}: {m['content'][:200]}" for m in recent
        )

    # Select prompt + temperature based on intent
    if intent == "document":
        prompt = get_document_generation_prompt(
            get_document_type(user_input), user_input
        )
        temp = 0.2
    elif intent == "term":
        term = (
            user_input.lower()
            .replace("explain", "")
            .replace("define",  "")
            .replace("what is", "")
            .strip()
        )
        prompt = get_term_explanation_prompt(term)
        temp   = 0.3
    else:
        prompt = get_question_prompt(user_input, history_ctx)
        temp   = 0.3

    model = st.session_state.selected_model

    with st.spinner("⚖️ Analysing your query…"):
        response = generate_response(
            system_prompt=SYSTEM_PROMPT,
            user_message=prompt,
            chat_history=st.session_state.chat_history[:-1],
            model=model,
            temperature=temp,
            max_tokens=4096,
        )

    add_to_history("assistant", response)
    st.rerun()


# ============================================================
# PDF UPLOAD
# ============================================================
def render_pdf_upload():
    st.markdown(
        '<div class="section-header">📄 Legal Document Analyser</div>',
        unsafe_allow_html=True,
    )
    st.markdown("""
    <div class="info-box">
        📌 Upload any legal PDF — contracts, agreements, notices, FIRs,
        court orders — and get an instant AI-powered analysis.
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "📎 Upload Legal PDF",
        type=["pdf"],
        help="Max 10 MB · PDF only",
    )

    if uploaded:
        ok, msg = validate_pdf(uploaded)
        if not ok:
            st.error(msg)
            return

        with st.spinner("📖 Extracting text…"):
            text, meta = extract_text_from_pdf(uploaded)
            st.session_state.pdf_text     = text
            st.session_state.pdf_metadata = meta
            st.session_state.pdf_filename = uploaded.name

        st.markdown(f"""
        <div class="success-box">
            ✅ <b>{uploaded.name}</b> — {meta['total_pages']} pages ·
            {meta['total_characters']:,} characters extracted
        </div>
        """, unsafe_allow_html=True)

        with st.expander("👁️ Preview extracted text", expanded=False):
            st.code(get_pdf_preview(text, 800), language=None)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown("**🔍 Choose analysis type:**")

        c1, c2, c3  = st.columns(3)
        full_btn    = c1.button("📋 Full Analysis",  use_container_width=True)
        summary_btn = c2.button("📝 Quick Summary",  use_container_width=True)
        risk_btn    = c3.button("🚨 Risk Analysis",  use_container_width=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        cq, cb  = st.columns([5, 1])
        cust_q  = cq.text_input(
            "Custom question",
            placeholder="e.g. What are the termination clauses?",
            label_visibility="collapsed",
        )
        ask_btn = cb.button("Ask →", key="pdf_ask")

        analysis_type = None
        if full_btn:    analysis_type = "full"
        if summary_btn: analysis_type = "summary"
        if risk_btn:    analysis_type = "risks"

        if analysis_type or (ask_btn and cust_q):
            model = st.session_state.selected_model

            with st.spinner("🔍 Analysing document…"):
                if ask_btn and cust_q:
                    prompt = (
                        f"Based on this legal document answer:\n\n"
                        f"QUESTION: {cust_q}\n\nDOCUMENT:\n{text[:5000]}"
                    )
                    title = f"💬 {cust_q}"
                else:
                    prompt = get_pdf_analysis_prompt(text, analysis_type)
                    title  = {
                        "full":    "📋 Full Analysis",
                        "summary": "📝 Summary",
                        "risks":   "🚨 Risk Report",
                    }[analysis_type]

                resp = generate_response(
                    system_prompt=SYSTEM_PROMPT,
                    user_message=prompt,
                    model=model,
                    temperature=0.2,
                    max_tokens=4096,
                )

            st.markdown(
                f"<div style='color:#818cf8;font-weight:700;"
                f"font-size:1.05em;margin:16px 0 8px;'>{title}</div>",
                unsafe_allow_html=True,
            )
            # ✅ Render with full markdown support
            st.markdown(resp)

            st.download_button(
                "⬇️ Download Report",
                data=f"# {title}\n\nFile: {uploaded.name}\n\n---\n\n{resp}",
                file_name=f"lawdecode_{uploaded.name.replace('.pdf','')}.md",
                mime="text/markdown",
            )
            add_to_history("user",      f"[PDF] {title}")
            add_to_history("assistant", resp)
            st.session_state.total_queries += 1

    else:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#1e293b,#1a2744);
                    border:2px dashed rgba(99,102,241,.3);
                    border-radius:16px; padding:40px;
                    text-align:center; margin:16px 0;">
            <div style="font-size:3em; margin-bottom:12px;">📄</div>
            <h3 style="color:#64748b; font-weight:500;">
                No document uploaded yet
            </h3>
            <p style="color:#475569; font-size:.9em;">
                Supports: contracts, agreements, notices, FIRs, court orders
            </p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# DOCUMENT GENERATOR
# ============================================================
def render_document_generator():
    st.markdown(
        '<div class="section-header">📝 Legal Document Generator</div>',
        unsafe_allow_html=True,
    )
    st.markdown("""
    <div class="info-box">
        🖊️ Generate professional legal document templates instantly.
        Always review with a qualified lawyer before official use.
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    doc_type = c1.selectbox("📋 Document type", [
        "FIR (First Information Report)",
        "Affidavit",
        "Rental / Lease Agreement",
        "Legal Notice",
        "Non-Disclosure Agreement (NDA)",
        "Employment Agreement",
        "Power of Attorney",
        "Sale Agreement",
        "Partnership Deed",
        "Demand Letter",
    ])
    jurisdiction = c2.selectbox("⚖️ Jurisdiction", [
        "India (General)", "Maharashtra", "Delhi",
        "Karnataka", "Tamil Nadu", "Gujarat",
        "Other Indian State", "International (Generic)",
    ])

    details = st.text_area(
        "📝 Describe your requirements",
        placeholder=(
            "Example — Rental Agreement:\n"
            "2BHK flat in Bandra, Mumbai. Rent ₹35,000/month, "
            "11-month tenure, 2 months security deposit."
        ),
        height=150,
        label_visibility="collapsed",
    )

    ca, cb, cc = st.columns(3)
    incl_instr  = ca.checkbox("📌 Include instructions", value=True)
    incl_warn   = cb.checkbox("⚠️ Include warnings",     value=True)
    formal_lang = cc.checkbox("🎩 Formal language",      value=True)

    _, gc, _ = st.columns([1, 2, 1])
    gen_btn = gc.button("⚡ Generate Document", use_container_width=True)

    if gen_btn:
        if not details or len(details.strip()) < 10:
            st.warning("Please provide more details.")
            return

        type_map = {
            "FIR (First Information Report)": "fir",
            "Affidavit":                      "affidavit",
            "Rental / Lease Agreement":       "rental",
            "Legal Notice":                   "legal_notice",
            "Non-Disclosure Agreement (NDA)": "nda",
            "Employment Agreement":           "employment",
            "Power of Attorney":              "power_of_attorney",
            "Sale Agreement":                 "sale_agreement",
            "Partnership Deed":               "partnership",
            "Demand Letter":                  "demand_letter",
        }
        itype = type_map.get(doc_type, "general")

        enhanced = (
            f"Document: {doc_type}\nJurisdiction: {jurisdiction}\n\n"
            f"Requirements: {details}\n\n"
            f"{'Include usage instructions. ' if incl_instr else ''}"
            f"{'Include legal warnings. '     if incl_warn  else ''}"
            f"{'Use formal legal language.'   if formal_lang else ''}"
        )

        model = st.session_state.selected_model

        with st.spinner(f"📝 Generating {doc_type}…"):
            resp = generate_response(
                system_prompt=SYSTEM_PROMPT,
                user_message=get_document_generation_prompt(itype, enhanced),
                model=model,
                temperature=0.15,
                max_tokens=4096,
            )

        st.markdown(
            f"<div style='color:#818cf8;font-weight:700;"
            f"font-size:1.05em;margin:16px 0 8px;'>"
            f"📄 Generated: {doc_type}</div>",
            unsafe_allow_html=True,
        )
        # ✅ Proper markdown rendering
        st.markdown(resp)

        d1, d2 = st.columns(2)
        d1.download_button(
            "⬇️ Download (.md)",
            data=f"# {doc_type}\n\n{resp}",
            file_name=f"{itype}_{datetime.now().strftime('%Y%m%d')}.md",
            mime="text/markdown",
        )
        d2.download_button(
            "⬇️ Download (.txt)",
            data=resp,
            file_name=f"{itype}_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
        )

        st.markdown("""
        <div class="warning-box">
            ⚠️ AI-generated template — review with a qualified lawyer before use.
        </div>
        """, unsafe_allow_html=True)

        add_to_history("user",      f"Generate {doc_type}: {details[:80]}…")
        add_to_history("assistant", resp)
        st.session_state.total_queries += 1


# ============================================================
# LEGAL TERMS
# ============================================================
def render_legal_terms():
    st.markdown(
        '<div class="section-header">📖 Legal Terms Dictionary</div>',
        unsafe_allow_html=True,
    )
    st.markdown("""
    <div class="info-box">
        🔍 Search any legal term for a plain-English explanation with
        examples, use cases, and relevant Indian laws.
    </div>
    """, unsafe_allow_html=True)

    cs, cb   = st.columns([5, 1])
    term_in  = cs.text_input(
        "Search",
        placeholder="e.g. Habeas Corpus, Force Majeure, Mens Rea…",
        label_visibility="collapsed",
    )
    expl_btn = cb.button("🔍 Explain", type="primary", use_container_width=True)

    popular = [
        "Habeas Corpus", "Mens Rea",      "Force Majeure",     "Res Judicata",
        "Caveat Emptor", "Estoppel",      "Prima Facie",       "Suo Motu",
        "Injunction",    "Bail",          "Cognizable Offence","Affidavit",
        "Writ Petition", "FIR",           "Contempt of Court", "PIL",
    ]

    cols    = st.columns(4)
    clicked = None
    for i, t in enumerate(popular):
        if cols[i % 4].button(t, key=f"pt_{t}", use_container_width=True):
            clicked = t

    active_term = None
    if expl_btn and term_in.strip():
        active_term = term_in.strip()
    elif clicked:
        active_term = clicked

    if active_term:
        model = st.session_state.selected_model

        with st.spinner(f"📚 Looking up '{active_term}'…"):
            resp = generate_response(
                system_prompt=SYSTEM_PROMPT,
                user_message=get_term_explanation_prompt(active_term),
                model=model,
                temperature=0.3,
                max_tokens=2048,
            )

        st.markdown(
            f"<div style='color:#818cf8;font-weight:700;"
            f"font-size:1.15em;margin:16px 0 10px;'>"
            f"📖 {active_term}</div>",
            unsafe_allow_html=True,
        )
        # ✅ Proper markdown rendering
        st.markdown(resp)

        st.download_button(
            "⬇️ Save explanation",
            data=f"# {active_term}\n\n{resp}",
            file_name=f"term_{active_term.replace(' ','_').lower()}.md",
            mime="text/markdown",
        )
        add_to_history("user",      f"Explain: {active_term}")
        add_to_history("assistant", resp)
        st.session_state.total_queries += 1


# ============================================================
# MAIN
# ============================================================
def main():
    load_dotenv()
    initialize_session_state()

    render_sidebar()
    render_header()

    # API connection check — runs once per session
    if st.session_state.api_status is None:
        with st.spinner("🔌 Connecting to AI engine…"):
            ok, msg = check_api_connection()
            st.session_state.api_status = msg
            st.session_state.api_ok     = ok

        if not ok:
            st.markdown(f"""
            <div class="error-box">
                <b>❌ API Connection Failed</b><br><br>
                {msg}<br><br>
                <b>Steps to fix:</b><br>
                1. Make sure <code>.env</code> contains
                   <code>GROQ_API_KEY=your_key</code><br>
                2. Get a free key at
                   <a href="https://console.groq.com"
                      style="color:#f87171;">console.groq.com</a><br>
                3. Restart: <code>streamlit run app.py</code>
            </div>
            """, unsafe_allow_html=True)
            st.stop()

    render_stats_bar()
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # Route to active section
    section = st.session_state.active_section
    if section == "💬 Ask Legal Question":
        render_chat()
    elif section == "📄 Upload PDF":
        render_pdf_upload()
    elif section == "📝 Generate Document":
        render_document_generator()
    elif section == "📖 Legal Terms":
        render_legal_terms()

    # Footer
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding:12px; color:#334155; font-size:.78em;">
        ⚖️ Not legal advice — consult a qualified attorney
        </span>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()