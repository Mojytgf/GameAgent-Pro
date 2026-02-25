import re

def is_game_request(text: str) -> bool:
    """
    Détecte si la requête concerne une demande de recommandation de jeu vidéo.
    Utilise des mots entiers pour éviter les faux positifs.
    """
    keywords = [
        "recommande", "jeu", "game", "conseil",
        "fps", "rpg", "stratégie", "action",
        "aventure", "multijoueur", "solo"
    ]

    pattern = r"\b(" + "|".join(keywords) + r")\b"
    return re.search(pattern, text.lower()) is not None