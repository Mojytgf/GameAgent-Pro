# tools/rawg_tool.py
import requests
from langchain.tools import tool

from functools import lru_cache
from settings import RAWG_API_KEY

def _ensure_api_key() -> bool:
    return bool(RAWG_API_KEY.strip())

@lru_cache(maxsize=32)
def get_infos_jeu(name: str) -> str:
    if not _ensure_api_key():
        return "RAWG indisponible: variable d'environnement RAWG_API_KEY manquante."

    try:
        url = f"https://api.rawg.io/api/games"
        params = {
            "key": RAWG_API_KEY,
            "search": name,
            "search_exact": True
        }
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            return f"Aucune information trouvée pour {name}."

        jeu = data["results"][0]
        genres = ", ".join([g["name"] for g in jeu.get("genres", [])])
        plateformes = ", ".join([p["platform"]["name"] for p in jeu.get("parent_platforms", [])])
        tags = ", ".join([t["name"] for t in jeu.get("tags", [])[:3]])
        description = jeu.get("description_raw", "Aucune description disponible.")[:200] + "..."

        return (
            f"🎮 {jeu.get('name')}\n"
            f"📅 Sortie: {jeu.get('released', 'N/A')}\n"
            f"⭐ Note: {jeu.get('rating', 'N/A')}/5\n"
            f"🏆 Metacritic: {jeu.get('metacritic', 'N/A')}\n"
            f"🎯 Genres: {genres}\n"
            f"🖥️ Plateformes: {plateformes}\n"
            f"🏷️ Tags: {tags}\n"
            f"⏱️ Durée: {jeu.get('playtime', 'N/A')}h\n"
            f"📖 Description: {description}"
        )
    except Exception as e:
        return f"Erreur API RAWG: {str(e)}"

def rechercher_jeux_similaires(genre: str) -> str:
    if not _ensure_api_key():
        return "RAWG indisponible: variable d'environnement RAWG_API_KEY manquante."

    try:
        url = "https://api.rawg.io/api/games"
        params = {
            "key": RAWG_API_KEY,
            "genres": genre.lower(),
            "ordering": "-rating",
            "page_size": 3,
            "metacritic": "80,100"
        }

        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            return f"Aucun jeu trouvé pour le genre '{genre}'."

        resultats = f"Top jeux {genre} sur RAWG :\n"
        for i, jeu in enumerate(data["results"], 1):
            resultats += (
                f"{i}. {jeu['name']} "
                f"(Note: {jeu.get('rating', 'N/A')}/5, "
                f"Metacritic: {jeu.get('metacritic', 'N/A')})\n"
            )

        return resultats
    except Exception as e:
        return f"Erreur: {str(e)}"