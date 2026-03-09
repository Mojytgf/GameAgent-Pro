import streamlit as st
from router_agent import route_query
from general_agent import general_agent
from game_agent import game_agent
from dataset_agent import dataset_agent
from sqlite_store import (
    init_db,
    create_conversation,
    add_message,
    get_stats,
    list_conversations,
    get_conversation_messages,
)

init_db()

st.set_page_config(
    page_title="GameAgent Pro",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: linear-gradient(160deg, #0f0c29 0%, #1a1a3e 40%, #24243e 100%);
}
#MainMenu, footer, header {visibility: hidden;}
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
.hero {
    text-align: center;
    padding: 1rem 0 0.4rem;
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
    margin-top: 6px;
}
button[data-baseweb="tab"] {
    font-weight: 600;
}
div[data-testid="stChatMessage"] {
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 6px;
    animation: msgIn 0.25s ease;
    border: 1px solid rgba(99, 102, 241, 0.08);
}
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(139,92,246,0.12));
}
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
hr { border-color: rgba(99, 102, 241, 0.12) !important; }
</style>
""",
    unsafe_allow_html=True,
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = create_conversation("streamlit")


with st.sidebar:
    conv_count, msg_count = get_stats()
    st.markdown("### 🎮 GameAgent Pro")
    st.markdown("Assistant gaming avec mode multi-onglets (chat + historique + guide).")
    st.divider()
    st.markdown(f"**Conversations**: {conv_count}")
    st.markdown(f"**Messages**: {msg_count}")
    st.divider()
    if st.button("🗑️ New conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.conversation_id = create_conversation("streamlit")
        st.rerun()

st.markdown(
    """
<div class="hero">
    <h1>🎮 GameAgent Pro</h1>
    <p>Interface type ChatGPT/Claude: chat principal, historique consultable et guide du systeme</p>
</div>
""",
    unsafe_allow_html=True,
)


def run_agent(user_input: str) -> str:
    route = route_query(user_input)
    add_message(st.session_state.conversation_id, "user", user_input, route)

    if route == "recommendation":
        response = game_agent(user_input)
    elif route == "dataset":
        response = dataset_agent(user_input)
    else:
        response = general_agent(user_input, st.session_state.chat_history)

    add_message(st.session_state.conversation_id, "assistant", response, route)
    return response


tab_chat, tab_history, tab_how, tab_about = st.tabs(
    ["💬 Chat", "🕘 Historique", "🧠 Comment ca marche", "✨ A propos"]
)

with tab_chat:
    SUGGESTIONS = [
        "🎯 Best RPGs of 2025",
        "👫 Top co-op games",
        "💰 Great games under $20",
        "🧩 Hidden indie gems",
        "🏆 Highest-rated this year",
        "⚔️ Games like Elden Ring",
    ]

    if not st.session_state.chat_history:
        st.markdown("Essayez une suggestion pour commencer:")
        cols = st.columns(3)
        for idx, suggestion in enumerate(SUGGESTIONS):
            with cols[idx % 3]:
                if st.button(suggestion, key=f"chip_{idx}", use_container_width=True):
                    st.session_state.chip_input = suggestion
                    st.rerun()

    for role, message in st.session_state.chat_history:
        with st.chat_message(role, avatar="🎮" if role == "assistant" else "🧑‍💻"):
            st.markdown(message)

    pending_chip = st.session_state.pop("chip_input", None)
    user_input = st.chat_input("Ask me about any game…")

    if not user_input and pending_chip:
        user_input = pending_chip

    if user_input:
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_input)
        st.session_state.chat_history.append(("user", user_input))

        with st.chat_message("assistant", avatar="🎮"):
            with st.spinner("Finding the perfect games for you…"):
                response = run_agent(user_input)
            st.markdown(response)

        st.session_state.chat_history.append(("assistant", response))

with tab_history:
    st.subheader("Historique des conversations")
    st.caption("Consulte les conversations loggees en SQLite (CLI + Streamlit).")

    if st.button("Actualiser l'historique", key="refresh_history"):
        st.rerun()

    conversations = list_conversations(limit=100)
    if not conversations:
        st.info("Aucune conversation enregistree pour le moment.")
    else:
        labels = [
            f"#{c['id']} | {c['channel']} | {c['started_at'][:19]} | {c['message_count']} msg"
            for c in conversations
        ]
        selected_label = st.selectbox("Choisir une conversation", labels)
        selected_idx = labels.index(selected_label)
        selected_conv = conversations[selected_idx]

        col1, col2, col3 = st.columns(3)
        col1.metric("Conversation ID", selected_conv["id"])
        col2.metric("Canal", str(selected_conv["channel"]))
        col3.metric("Messages", selected_conv["message_count"])

        st.caption(f"Debut: {selected_conv['started_at']} | Fin: {selected_conv['ended_at'] or 'en cours'}")

        messages = get_conversation_messages(int(selected_conv["id"]))
        if not messages:
            st.warning("Pas de messages dans cette conversation.")
        else:
            for msg in messages:
                with st.chat_message(msg["role"], avatar="🎮" if msg["role"] == "assistant" else "🧑‍💻"):
                    meta = f"`{msg['created_at'][:19]}`"
                    if msg["route"]:
                        meta += f" • route: `{msg['route']}`"
                    st.markdown(meta)
                    st.markdown(msg["content"])

with tab_how:
    st.subheader("Comment ca marche")
    st.markdown(
        """
1. Router: classifie la question (`general`, `recommendation`, `dataset`).
2. Recommendation: recherche semantique dans Elasticsearch + enrichissement RAWG.
3. Dataset: reponses analytiques via requetes Elasticsearch.
4. Logging: toutes les interactions sont enregistrees dans SQLite.
        """
    )

    st.code(
        """
Utilisateur -> Router Agent
             -> (recommendation) Game Agent -> Elasticsearch + RAWG -> Reponse
             -> (dataset) Dataset Agent -> Elasticsearch -> Reponse
             -> (general) General Agent -> Reponse
Toutes les requetes/reponses -> SQLite (conversations, messages)
        """.strip(),
        language="text",
    )

    st.info("Ce design simule une interface de copilote conversationnel avec separation claire: chat, audit/historique, et documentation integree.")

with tab_about:
    st.subheader("A propos de cette interface")
    st.markdown(
        """
- Mode chat principal similaire aux assistants IA modernes.
- Onglet historique pour auditer les conversations et les routes agentes.
- Onglet pedagogique integre pour expliquer le pipeline.
- Base SQLite persistante grace au volume Docker `sqlite-data`.
        """
    )

    st.warning("Cette interface est une simulation UX inspirée des outils conversationnels, mais les modeles et la logique restent ceux de votre stack locale (Ollama + LangChain + Elasticsearch).")
