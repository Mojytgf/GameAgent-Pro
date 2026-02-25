from langchain_elasticsearch.vectorstores import ElasticsearchStore
from langchain_huggingface.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = ElasticsearchStore(
    es_url="http://rag-elasticsearch:9200",
    index_name="rag",
    embedding=embeddings
)

def dataset_agent(user_input: str) -> str:
    user_input = user_input.lower()

    try:
        # Récupérer tous les jeux
        results = vectorstore._store.client.search(
            index="rag",
            body={
                "size": 500,
                "query": {"match_all": {}}
            }
        )

        hits = results["hits"]["hits"]

        if not hits:
            return "Aucun jeu trouvé dans le dataset."

        # -------------------------
        # 1️⃣ Taille du dataset
        # -------------------------
        if any(word in user_input for word in ["taille", "combien", "nombre"]):
            total = results["hits"]["total"]["value"]
            return f"Le dataset contient **{total} jeux**."

        # -------------------------
        # 2️⃣ Jeu le plus récent
        # -------------------------
        if "récent" in user_input or "dernier" in user_input:
            # Trier par "released"
            sorted_hits = sorted(
                hits,
                key=lambda h: h["_source"].get("released") or "",
                reverse=True
            )
            most_recent = sorted_hits[0]["_source"]
            name = most_recent.get("name", "Inconnu")
            date = most_recent.get("released", "Date inconnue")
            return f"Le jeu le plus récent est **{name}**, sorti le {date}."

        # -------------------------
        # 3️⃣ Jeu le plus ancien
        # -------------------------
        if "ancien" in user_input or "premier" in user_input:
            sorted_hits = sorted(
                hits,
                key=lambda h: h["_source"].get("released") or ""
            )
            oldest = sorted_hits[0]["_source"]
            name = oldest.get("name", "Inconnu")
            date = oldest.get("released", "Date inconnue")
            return f"Le jeu le plus ancien est **{name}**, sorti le {date}."

        return "Je peux répondre aux questions sur : taille du dataset, jeu le plus récent ou plus ancien."

    except Exception as e:
        return f"Erreur lors de l'analyse du dataset : {str(e)}"