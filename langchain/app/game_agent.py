from langchain_elasticsearch.vectorstores import ElasticsearchStore
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict, List
from langchain_core.documents import Document
from functools import lru_cache
from langchain_ollama import ChatOllama

# =============================
# INITIALISATION
# =============================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = ElasticsearchStore(
    es_url="http://rag-elasticsearch:9200",
    index_name="rag",
    embedding=embeddings
)

llm = ChatOllama(
    model="llama3",
    base_url="http://rag-ollama:11434",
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
    answer: str

# =============================
# NODE 1 – RETRIEVE
# =============================

def retrieve_games(state: GameState):
    docs = vectorstore.similarity_search(state["input"], k=5)
    return {"context": docs}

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
            except:
                infos += f"\n{'='*40}\nInfos indisponibles pour {nom}\n"

    # Fallback intelligent par genre
    if not infos:
        if "fps" in user_input:
            genre = "FPS"
        elif "rpg" in user_input:
            genre = "RPG"
        elif "stratégie" in user_input:
            genre = "Strategy"
        else:
            genre = "Action"

        try:
            from tools.rawg_tool import rechercher_jeux_similaires
            infos = rechercher_jeux_similaires(genre)
        except:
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
         "Préférences : {preferences}\n\n"
         "Jeux disponibles :\n{context}\n\n"
         "Infos supplémentaires :\n{infos_rawg}\n\n"
         "Instructions :\n"
         "1. Sélectionne les 3 jeux les plus pertinents.\n"
         "2. Classe du plus au moins recommandé.\n"
         "3. Justifie précisément.\n"
         "4. Si aucune correspondance pertinente n'existe, explique pourquoi.\n"
         ),
        ("human", "Fais une recommandation personnalisée.")
    ])

    chain = prompt_game | llm
    response = chain.invoke({
        "preferences": state["input"],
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