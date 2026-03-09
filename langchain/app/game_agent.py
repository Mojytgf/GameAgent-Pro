from langchain_elasticsearch.vectorstores import ElasticsearchStore
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict, List, Dict
from langchain_core.documents import Document
from functools import lru_cache
from langchain_ollama import ChatOllama
from settings import (
    ES_URL,
    ES_INDEX,
    OLLAMA_MODEL,
    OLLAMA_URL,
    RETRIEVAL_K,
    FINAL_RECOMMENDATIONS,
)

# =============================
# INITIALISATION
# =============================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = ElasticsearchStore(
    es_url=ES_URL,
    index_name=ES_INDEX,
    embedding=embeddings
)

llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_URL,
    temperature=0.3
)

@lru_cache(maxsize=32)
def get_cached_infos_jeu(name: str) -> str:
    from tools.rawg_tool import get_infos_jeu
    return get_infos_jeu(name)

# =============================
# ÉTAT
# =============================

class GameState(TypedDict):
    input: str
    context: List[Document]
    infos_rawg: str
    preferences: Dict[str, str]
    answer: str


def extract_preferences(user_input: str) -> Dict[str, str]:
    text = user_input.lower()

    genre = ""
    platform = ""
    mode = ""
    budget = ""

    for g in ["rpg", "fps", "action", "stratégie", "strategy", "aventure", "simulation", "indie"]:
        if g in text:
            genre = g
            break

    for p in ["pc", "ps5", "ps4", "xbox", "switch", "mobile"]:
        if p in text:
            platform = p
            break

    if "coop" in text or "co-op" in text or "multijoueur" in text:
        mode = "multi"
    elif "solo" in text:
        mode = "solo"

    if "gratuit" in text or "free" in text:
        budget = "free"
    elif "€" in text or "$" in text or "moins de" in text:
        budget = "bounded"

    return {
        "genre": genre,
        "platform": platform,
        "mode": mode,
        "budget": budget,
    }


def _score_doc(doc: Document, preferences: Dict[str, str], user_input: str) -> int:
    score = 0
    meta = doc.metadata
    text = f"{doc.page_content} {meta}".lower()

    if preferences.get("genre") and preferences["genre"] in text:
        score += 3

    if preferences.get("platform") and preferences["platform"] in text:
        score += 2

    if preferences.get("mode") == "multi" and ("multiplayer" in text or "co-op" in text):
        score += 1
    if preferences.get("mode") == "solo" and "singleplayer" in text:
        score += 1

    # Soft bonus when user keywords appear in content.
    for token in user_input.lower().split():
        if len(token) > 3 and token in text:
            score += 1

    return score

# =============================
# NODE 1 – RETRIEVE
# =============================

def retrieve_games(state: GameState):
    preferences = extract_preferences(state["input"])
    docs = vectorstore.similarity_search(state["input"], k=RETRIEVAL_K)

    # Lightweight filtering with fallback to original retrieval if too strict.
    filtered_docs = []
    for doc in docs:
        text = f"{doc.page_content} {doc.metadata}".lower()
        if preferences["genre"] and preferences["genre"] not in text:
            continue
        if preferences["platform"] and preferences["platform"] not in text:
            continue
        filtered_docs.append(doc)

    if len(filtered_docs) < FINAL_RECOMMENDATIONS:
        filtered_docs = docs

    reranked = sorted(
        filtered_docs,
        key=lambda d: _score_doc(d, preferences, state["input"]),
        reverse=True,
    )
    return {"context": reranked[: max(FINAL_RECOMMENDATIONS * 2, FINAL_RECOMMENDATIONS)], "preferences": preferences}

# =============================
# NODE 2 – ENRICHIR
# =============================

def enrichir_rawg(state: GameState):

    infos = ""
    jeux_deja_traités = set()
    user_input = state["input"].lower()

    for doc in state["context"][:3]:
        nom = doc.metadata.get("name", "")
        if nom and nom not in jeux_deja_traités:
            jeux_deja_traités.add(nom)
            try:
                info = get_cached_infos_jeu(nom)
                infos += f"\n{'='*40}\n{info}\n"
            except Exception as exc:
                infos += f"\n{'='*40}\nInfos indisponibles pour {nom}\n"

    # Fallback intelligent par genre
    if not infos:
        genre = "Action"
        pref_genre = state.get("preferences", {}).get("genre", "")
        if pref_genre:
            if pref_genre == "stratégie":
                genre = "Strategy"
            else:
                genre = pref_genre.upper()
        elif "fps" in user_input:
            genre = "FPS"
        elif "rpg" in user_input:
            genre = "RPG"
        elif "stratégie" in user_input:
            genre = "Strategy"

        try:
            from tools.rawg_tool import rechercher_jeux_similaires
            infos = rechercher_jeux_similaires(genre)
        except Exception:
            infos = "Aucun jeu similaire trouvé."

    return {"infos_rawg": infos}

# =============================
# NODE 3 – RECOMMANDER
# =============================

def recommander_jeux(state: GameState):

    context_text = ""
    for i, doc in enumerate(state["context"], 1):
        m = doc.metadata
        context_text += (
            f"{i}. {m.get('name', '?')} | "
            f"Genre: {m.get('genres', '?')} | "
            f"Note: {m.get('rating', '?')}/5 | "
            f"Plateformes: {m.get('platforms', '?')}\n"
        )

    prompt_game = ChatPromptTemplate.from_messages([
        ("system",
         "Tu es un expert en recommandation de jeux vidéo.\n"
         "Réponds UNIQUEMENT en français.\n\n"
         "Préférences : {preferences}\n"
         "Profil extrait : {preferences_struct}\n\n"
         "Jeux disponibles :\n{context}\n\n"
         "Infos supplémentaires :\n{infos_rawg}\n\n"
         "Instructions :\n"
         "1. Sélectionne les jeux les plus pertinents.\n"
         "2. Classe du plus au moins recommandé.\n"
         "3. Justifie précisément.\n"
         "4. Si aucune correspondance pertinente n'existe, explique pourquoi.\n"
         "5. Mentionne explicitement les contraintes respectées (plateforme, genre, budget, solo/multi) quand disponibles.\n"
         ),
        ("human", "Fais une recommandation personnalisée.")
    ])

    chain = prompt_game | llm
    response = chain.invoke({
        "preferences": state["input"],
        "preferences_struct": state.get("preferences", {}),
        "context": context_text,
        "infos_rawg": state["infos_rawg"]
    })

    return {"answer": response.content}

# =============================
# PIPELINE
# =============================

builder = StateGraph(GameState)

builder.add_node("retrieve", retrieve_games)
builder.add_node("enrichir", enrichir_rawg)
builder.add_node("recommander", recommander_jeux)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "enrichir")
builder.add_edge("enrichir", "recommander")
builder.add_edge("recommander", END)

game_graph = builder.compile()

# IMPORTANT : export pour Streamlit
graph = game_graph

def game_agent(user_input: str) -> str:
    result = game_graph.invoke({"input": user_input})
    return result["answer"]