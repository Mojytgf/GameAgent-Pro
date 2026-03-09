from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from settings import OLLAMA_MODEL, OLLAMA_URL

# LLM dédié au routing (température 0 = décisions stables)
router_llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_URL,
    temperature=0
)

router_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Tu es un agent routeur intelligent.\n\n"
     "Ta tâche est de classifier la requête utilisateur "
     "dans UNE des catégories suivantes :\n\n"
     "- general → salutations, questions générales\n"
     "- recommendation → demande de recommandation de jeu\n"
     "- dataset → question analytique sur la base de données (ex: plus récent, combien, statistiques)\n\n"
     "Réponds UNIQUEMENT par le nom exact de la catégorie.\n"
     "Ne donne aucune explication."
     ),
    ("human", "{input}")
])

def route_query(user_input: str) -> str:
    chain = router_prompt | router_llm
    response = chain.invoke({"input": user_input}).content.strip().lower()

    # Sécurité : fallback si le modèle dérape
    if response not in ["general", "recommendation", "dataset"]:
        return "general"

    return response