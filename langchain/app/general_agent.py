from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_ollama import ChatOllama
from utils import is_game_request
from settings import OLLAMA_MODEL, OLLAMA_URL

# Initialisation du modèle
llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_URL, temperature=0.3)

def format_chat_history(chat_history):
    """Formate l'historique pour le prompt."""
    messages = []
    for role, content in chat_history:
        if role == "user":
            messages.append(("human", content))
        else:
            messages.append(("ai", content))
    return messages

# Prompt amélioré pour l'agent principal
prompt_general = ChatPromptTemplate.from_messages([
    ("system",
     "Tu es un assistant généraliste intelligent et poli. "
     "Ta mission est de répondre aux questions générales, gérer les salutations, "
     "et rediriger vers l'agent spécialisé si l'utilisateur demande une recommandation de jeu vidéo.\n\n"
     "Règles à suivre :\n"
     "1. Réponds UNIQUEMENT en français.\n"
     "2. Si l'utilisateur dit 'salut', 'bonjour', ou une variante, réponds de manière amicale et propose ton aide.\n"
     "3. Si la question est générale (ex: 'Qu'est-ce que GameAgent ?'), réponds de manière informative.\n"
     "4. Si l'utilisateur demande une recommandation de jeu (mots-clés : 'recommande', 'jeu', 'game', 'conseil', 'FPS', 'RPG', etc.), "
     "redirige vers l'agent spécialisé avec une phrase du type : "
     "'Je vais transférer ta demande à notre expert en jeux vidéo pour des recommandations personnalisées !'\n"
     "5. Si la question est hors-sujet ou incompréhensible, demande poliment de préciser.\n\n"
     "Historique de la conversation : {chat_history}"
     ),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}")
])

# Fonction pour l'agent principal avec gestion des cas limites
def general_agent(user_input: str, chat_history=None) -> str:
    if chat_history is None:
        chat_history = []

    if is_game_request(user_input):
        return (
            "Je vais transférer ta demande à notre expert en jeux vidéo "
            "pour des recommandations personnalisées ! 🎮"
        )

    # Formate l'historique pour le prompt
    formatted_history = format_chat_history(chat_history)

    chain = prompt_general | llm
    response = chain.invoke({
        "input": user_input,
        "chat_history": formatted_history
    })
    return response.content
