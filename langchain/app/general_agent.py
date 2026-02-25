from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from utils import is_game_request

# Initialisation du modèle
llm = ChatOllama(model="llama3", base_url="http://rag-ollama:11434", temperature=0.3)  # Température réduite pour plus de précision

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
     "Exemples de réponses :\n"
     "- Utilisateur : 'Salut !' → Réponse : 'Salut ! 😊 Comment puis-je t'aider aujourd'hui ?'\n"
     "- Utilisateur : 'Qu'est-ce que GameAgent ?' → Réponse : 'GameAgent est un assistant qui te recommande des jeux vidéo en fonction de tes préférences !'\n"
     "- Utilisateur : 'Recommande-moi un jeu RPG' → Réponse : 'Je vais transférer ta demande à notre expert en jeux vidéo !'\n"
     "- Utilisateur : 'Quel temps fait-il ?' → Réponse : 'Désolé, je ne peux pas répondre à cette question. Je suis spécialisé dans les jeux vidéo !'\n"
     ),
    ("human", "{input}")
])

# Fonction pour l'agent principal avec gestion des cas limites
def general_agent(user_input: str) -> str:

    if is_game_request(user_input):
        return (
            "Je vais transférer ta demande à notre expert en jeux vidéo "
            "pour des recommandations personnalisées ! 🎮"
        )

    chain = prompt_general | llm
    response = chain.invoke({"input": user_input})
    return response.content
