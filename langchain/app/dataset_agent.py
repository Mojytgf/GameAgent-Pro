from elasticsearch import Elasticsearch
from settings import ES_URL, ES_INDEX

es_client = Elasticsearch(ES_URL)


def _get_total_games() -> int:
    response = es_client.count(index=ES_INDEX, query={"match_all": {}})
    return int(response.get("count", 0))


def _get_recent_or_oldest(order: str = "desc"):
    try:
        response = es_client.search(
            index=ES_INDEX,
            size=1,
            query={"match_all": {}},
            sort=[{"released.keyword": {"order": order}}],
            _source=["name", "released"],
        )
        hits = response.get("hits", {}).get("hits", [])
        if not hits:
            return "Inconnu", "Date inconnue"
        src = hits[0].get("_source", {})
        return src.get("name", "Inconnu"), src.get("released", "Date inconnue")
    except Exception:
        # Fallback if released.keyword is unavailable in mapping.
        response = es_client.search(
            index=ES_INDEX,
            size=1000,
            query={"match_all": {}},
            _source=["name", "released"],
        )
        hits = response.get("hits", {}).get("hits", [])
        if not hits:
            return "Inconnu", "Date inconnue"
        ordered = sorted(
            hits,
            key=lambda h: (h.get("_source", {}).get("released") or ""),
            reverse=(order == "desc"),
        )
        src = ordered[0].get("_source", {})
        return src.get("name", "Inconnu"), src.get("released", "Date inconnue")

def dataset_agent(user_input: str) -> str:
    user_input = user_input.lower()

    try:
        total = _get_total_games()
        if total == 0:
            return "Aucun jeu trouvé dans le dataset."

        # -------------------------
        # 1️⃣ Taille du dataset
        # -------------------------
        if any(word in user_input for word in ["taille", "combien", "nombre"]):
            return f"Le dataset contient **{total} jeux**."

        # -------------------------
        # 2️⃣ Jeu le plus récent
        # -------------------------
        if "récent" in user_input or "dernier" in user_input:
            name, date = _get_recent_or_oldest(order="desc")
            return f"Le jeu le plus récent est **{name}**, sorti le {date}."

        # -------------------------
        # 3️⃣ Jeu le plus ancien
        # -------------------------
        if "ancien" in user_input or "premier" in user_input:
            name, date = _get_recent_or_oldest(order="asc")
            return f"Le jeu le plus ancien est **{name}**, sorti le {date}."

        return "Je peux répondre aux questions sur : taille du dataset, jeu le plus récent ou plus ancien."

    except Exception as e:
        return f"Erreur lors de l'analyse du dataset : {str(e)}"