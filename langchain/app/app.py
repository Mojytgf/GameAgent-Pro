import streamlit as st
from router_agent import route_query
from general_agent import general_agent
from game_agent import game_agent
from dataset_agent import dataset_agent
# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GameAgent Pro",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed",
)
# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Fonts ─────────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
/* ── App background ────────────────────────────────────────────────────── */
.stApp {
    background: linear-gradient(160deg, #0f0c29 0%, #1a1a3e 40%, #24243e 100%);
}
/* ── Hide default Streamlit chrome ─────────────────────────────────────── */
#MainMenu, footer, header {visibility: hidden;}
/* ── Sidebar ───────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: rgba(15, 12, 41, 0.95);
    border-right: 1px solid rgba(99, 102, 241, 0.15);
}
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown li,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e2e8f0 !important;
}
/* ── Hero header ───────────────────────────────────────────────────────── */
.hero {
    text-align: center;
    padding: 1.2rem 0 0.6rem;
}
.hero h1 {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #818cf8, #6366f1, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0;
}
.hero p {
    color: #94a3b8;
    font-size: 0.95rem;
    margin-top: 4px;
}
/* ── Quick-action chips ────────────────────────────────────────────────── */
.chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin-bottom: 1rem;
}
/* ── Chat messages ─────────────────────────────────────────────────────── */
div[data-testid="stChatMessage"] {
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 6px;
    animation: msgIn 0.25s ease;
    border: 1px solid rgba(99, 102, 241, 0.08);
}
/* user bubble */
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(139,92,246,0.12));
}
/* assistant bubble */
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: rgba(30, 30, 60, 0.55);
    backdrop-filter: blur(6px);
}
div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li {
    color: #e2e8f0 !important;
    line-height: 1.6;
}
@keyframes msgIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
/* ── Chat input bar ────────────────────────────────────────────────────── */
div[data-testid="stChatInput"] {
    background: rgba(15, 12, 41, 0.85) !important;
    border: 1px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(8px);
}
div[data-testid="stChatInput"] textarea {
    color: #e2e8f0 !important;
    caret-color: #818cf8;
}
/* ── Buttons (chips / sidebar) ─────────────────────────────────────────── */
.stButton > button {
    background: rgba(99, 102, 241, 0.12);
    color: #c4b5fd !important;
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 20px;
    padding: 6px 16px;
    font-size: 0.85rem;
    font-weight: 500;
    transition: all 0.2s ease;
    white-space: nowrap;
}
.stButton > button:hover {
    background: rgba(99, 102, 241, 0.28);
    border-color: #818cf8;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2);
}
/* ── Scrollbar ─────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.35); border-radius: 8px; }
/* ── Spinner ───────────────────────────────────────────────────────────── */
.stSpinner > div { border-top-color: #818cf8 !important; }
/* ── Divider line ──────────────────────────────────────────────────────── */
hr { border-color: rgba(99, 102, 241, 0.12) !important; }
</style>
""",
    unsafe_allow_html=True,
)
# ── Sidebar ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎮 GameAgent Pro")
    st.markdown(
        "Your smart gaming assistant — ask for **recommendations**, "
        "**game info**, **comparisons**, or anything gaming-related."
    )
    st.divider()
    st.markdown("#### 💡 Tips")
    st.markdown(
        """
- Be specific: *"Best co-op RPGs on PC under $30"*
- Ask follow-ups to refine results
- Mention genres, platforms, or moods you like
- You can ask about game stats & datasets too
"""
    )
    st.divider()
    if st.button("🗑️  New conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    st.markdown(
        "<p style='text-align:center;color:#475569;font-size:0.75rem;margin-top:2rem;'>"
        "Powered by Mistral AI</p>",
        unsafe_allow_html=True,
    )
# ── Header ───────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="hero">
    <h1>🎮 GameAgent Pro</h1>
    <p>Your AI-powered gaming recommendation assistant</p>
</div>
""",
    unsafe_allow_html=True,
)
# ── Session state init ───────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
# ── Quick-action chips (shown only when chat is empty) ───────────────────
SUGGESTIONS = [
    "🎯 Best RPGs of 2025",
    "👫 Top co-op games",
    "💰 Great games under $20",
    "🧩 Hidden indie gems",
    "🏆 Highest-rated this year",
    "⚔️ Games like Elden Ring",
]
if not st.session_state.chat_history:
    st.markdown(
        "<p style='text-align:center;color:#64748b;font-size:0.88rem;margin-bottom:6px;'>"
        "Try one of these to get started:</p>",
        unsafe_allow_html=True,
    )
    cols = st.columns(3)
    for idx, suggestion in enumerate(SUGGESTIONS):
        with cols[idx % 3]:
            if st.button(suggestion, key=f"chip_{idx}", use_container_width=True):
                st.session_state.chip_input = suggestion
                st.rerun()
# ── Display chat history ─────────────────────────────────────────────────
for role, message in st.session_state.chat_history:
    with st.chat_message(role, avatar="🎮" if role == "assistant" else "🧑‍💻"):
        st.markdown(message)
# ── Resolve pending chip input ───────────────────────────────────────────
pending_chip = st.session_state.pop("chip_input", None)
# ── Chat input ───────────────────────────────────────────────────────────
user_input = st.chat_input("Ask me about any game…")
# Use chip input if no typed input
if not user_input and pending_chip:
    user_input = pending_chip
if user_input:
    # Show & store user message
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(user_input)
    st.session_state.chat_history.append(("user", user_input))
    # Generate response
    with st.chat_message("assistant", avatar="🎮"):
        with st.spinner("Finding the perfect games for you…"):
            route = route_query(user_input)
            if route == "recommendation":
                response = game_agent(user_input)
            elif route == "dataset":
                response = dataset_agent(user_input)
            else:
                response = general_agent(user_input, st.session_state.chat_history)
        st.markdown(response)
    st.session_state.chat_history.append(("assistant", response))