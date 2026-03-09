from elasticsearch import Elasticsearch
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_elasticsearch.vectorstores import ElasticsearchStore
from langchain_core.documents import Document
import pandas as pd
import math
from settings import ES_URL, ES_INDEX, MAX_INDEX_DOCS

# ============================================
# NETTOYAGE BASE ELASTICSEARCH
# ============================================
Elasticsearch(ES_URL).options(
    ignore_status=[400, 404]
).indices.delete(index=ES_INDEX)

print("🗑️  Base nettoyée")

# ============================================
# CONNEXION VECTORSTORE
# ============================================
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = ElasticsearchStore(
    es_url=ES_URL,
    index_name=ES_INDEX,
    embedding=embeddings
)

print("✅ Connexion Elasticsearch OK")

# ============================================
# FONCTION DE NETTOYAGE DES VALEURS
# ============================================
def nettoyer_valeur(val, defaut="N/A"):
    """Nettoie les valeurs NaN/None pour Elasticsearch"""
    if val is None:
        return defaut
    if isinstance(val, float) and math.isnan(val):
        return defaut
    valeur = str(val).strip()
    return valeur if valeur != "" and valeur != "nan" else defaut

# ============================================
# CHARGEMENT ET NETTOYAGE DU DATASET
# ============================================
print("📂 Chargement du dataset...")

try:
    # Charger le CSV RAWG
    df = pd.read_csv("data/games.csv", low_memory=False)

    print(f"📊 Colonnes disponibles : {df.columns.tolist()}")

    # Garder les colonnes utiles si elles existent
    colonnes_utiles = [
        "name", "released", "rating",
        "genres", "platforms", "tags",
        "metacritic", "playtime"
    ]
    colonnes_presentes = [c for c in colonnes_utiles if c in df.columns]
    df = df[colonnes_presentes]

    # Nettoyer : supprimer lignes sans nom
    df = df.dropna(subset=["name"])

    # Filtrer : garder jeux avec une note valide >= 3.5
    if "rating" in df.columns:
        df = df[pd.to_numeric(df["rating"], errors="coerce") >= 3.5]

    # Limiter le volume d'indexation seulement si configuré.
    if MAX_INDEX_DOCS > 0:
        df = df.head(MAX_INDEX_DOCS)

    print(f"📊 {len(df)} jeux chargés depuis le CSV")

except FileNotFoundError:
    # Si pas de CSV, utiliser des données de démonstration
    print("⚠️  CSV non trouvé dans data/games.csv")
    print("⚠️  Utilisation des données de démonstration")

    demo_data = [
        {
            "name": "The Witcher 3: Wild Hunt",
            "released": "2015-05-19",
            "rating": 4.7,
            "genres": "RPG, Action",
            "platforms": "PC, PS4, Xbox One, Nintendo Switch",
            "tags": "open world, fantasy, story rich, mature",
            "metacritic": 92,
            "playtime": 80
        },
        {
            "name": "Red Dead Redemption 2",
            "released": "2018-10-26",
            "rating": 4.7,
            "genres": "Action, Adventure",
            "platforms": "PC, PS4, Xbox One",
            "tags": "open world, western, story rich, realistic",
            "metacritic": 97,
            "playtime": 60
        },
        {
            "name": "The Legend of Zelda: Breath of the Wild",
            "released": "2017-03-03",
            "rating": 4.8,
            "genres": "Action, Adventure, RPG",
            "platforms": "Nintendo Switch",
            "tags": "open world, exploration, adventure, puzzle",
            "metacritic": 97,
            "playtime": 50
        },
        {
            "name": "Elden Ring",
            "released": "2022-02-25",
            "rating": 4.7,
            "genres": "RPG, Action",
            "platforms": "PC, PS5, Xbox Series X",
            "tags": "souls-like, open world, difficult, dark fantasy",
            "metacritic": 96,
            "playtime": 60
        },
        {
            "name": "God of War",
            "released": "2018-04-20",
            "rating": 4.7,
            "genres": "Action, Adventure",
            "platforms": "PC, PS4, PS5",
            "tags": "story rich, mythology, action, adventure",
            "metacritic": 94,
            "playtime": 25
        },
        {
            "name": "Minecraft",
            "released": "2011-11-18",
            "rating": 4.4,
            "genres": "Sandbox, Survival",
            "platforms": "PC, PS4, Xbox One, Mobile, Switch",
            "tags": "sandbox, survival, creative, building, crafting",
            "metacritic": 93,
            "playtime": 100
        },
        {
            "name": "Grand Theft Auto V",
            "released": "2013-09-17",
            "rating": 4.5,
            "genres": "Action, Adventure",
            "platforms": "PC, PS4, Xbox One, PS5",
            "tags": "open world, crime, multiplayer, action",
            "metacritic": 97,
            "playtime": 45
        },
        {
            "name": "Cyberpunk 2077",
            "released": "2020-12-10",
            "rating": 4.1,
            "genres": "RPG, Action",
            "platforms": "PC, PS5, Xbox Series X",
            "tags": "open world, futuristic, story rich, rpg",
            "metacritic": 86,
            "playtime": 50
        },
        {
            "name": "Hollow Knight",
            "released": "2017-02-24",
            "rating": 4.6,
            "genres": "Platformer, Action, Indie",
            "platforms": "PC, Nintendo Switch, PS4, Xbox One",
            "tags": "metroidvania, difficult, atmospheric, indie",
            "metacritic": 87,
            "playtime": 40
        },
        {
            "name": "Hades",
            "released": "2020-09-17",
            "rating": 4.6,
            "genres": "Roguelike, Action, Indie",
            "platforms": "PC, Nintendo Switch, PS4, PS5",
            "tags": "roguelike, fast-paced, story rich, indie",
            "metacritic": 93,
            "playtime": 30
        },
        {
            "name": "Dark Souls III",
            "released": "2016-04-12",
            "rating": 4.5,
            "genres": "RPG, Action",
            "platforms": "PC, PS4, Xbox One",
            "tags": "souls-like, difficult, dark fantasy, action",
            "metacritic": 89,
            "playtime": 35
        },
        {
            "name": "Stardew Valley",
            "released": "2016-02-26",
            "rating": 4.5,
            "genres": "Simulation, RPG, Indie",
            "platforms": "PC, Mobile, Nintendo Switch, PS4",
            "tags": "farming, relaxing, indie, simulation, casual",
            "metacritic": 89,
            "playtime": 60
        },
        {
            "name": "Portal 2",
            "released": "2011-04-19",
            "rating": 4.6,
            "genres": "Puzzle, Platformer",
            "platforms": "PC, PS3, Xbox 360",
            "tags": "puzzle, co-op, funny, sci-fi, story rich",
            "metacritic": 95,
            "playtime": 10
        },
        {
            "name": "Fortnite",
            "released": "2017-07-25",
            "rating": 3.7,
            "genres": "Battle Royale, Shooter",
            "platforms": "PC, PS4, Xbox One, Mobile, Switch",
            "tags": "battle royale, multiplayer, free to play, shooter",
            "metacritic": 81,
            "playtime": 100
        },
        {
            "name": "Among Us",
            "released": "2018-11-16",
            "rating": 3.9,
            "genres": "Party, Multiplayer, Indie",
            "platforms": "PC, Mobile, Nintendo Switch",
            "tags": "multiplayer, social, party, indie, online",
            "metacritic": 85,
            "playtime": 5
        },
        {
            "name": "Sekiro: Shadows Die Twice",
            "released": "2019-03-22",
            "rating": 4.6,
            "genres": "Action, RPG",
            "platforms": "PC, PS4, Xbox One",
            "tags": "souls-like, difficult, japanese, action, stealth",
            "metacritic": 90,
            "playtime": 30
        },
        {
            "name": "Monster Hunter: World",
            "released": "2018-01-26",
            "rating": 4.4,
            "genres": "Action, RPG",
            "platforms": "PC, PS4, Xbox One",
            "tags": "co-op, hunting, action, rpg, multiplayer",
            "metacritic": 90,
            "playtime": 100
        },
        {
            "name": "Disco Elysium",
            "released": "2019-10-15",
            "rating": 4.6,
            "genres": "RPG, Adventure",
            "platforms": "PC, PS4, PS5, Xbox",
            "tags": "story rich, detective, choices matter, rpg",
            "metacritic": 97,
            "playtime": 30
        },
        {
            "name": "Celeste",
            "released": "2018-01-25",
            "rating": 4.5,
            "genres": "Platformer, Indie",
            "platforms": "PC, Nintendo Switch, PS4, Xbox One",
            "tags": "difficult, platformer, story, indie, pixel art",
            "metacritic": 94,
            "playtime": 15
        },
        {
            "name": "Divinity: Original Sin 2",
            "released": "2017-09-14",
            "rating": 4.6,
            "genres": "RPG, Strategy",
            "platforms": "PC, PS4, Xbox One, Switch",
            "tags": "turn-based, rpg, co-op, story rich, fantasy",
            "metacritic": 93,
            "playtime": 100
        }
    ]
    df = pd.DataFrame(demo_data)

# ============================================
# CRÉER LES DOCUMENTS LANGCHAIN
# ============================================
print("📝 Création des documents LangChain...")

documents = []

for _, row in df.iterrows():

    # Nettoyer chaque valeur
    nom        = nettoyer_valeur(row.get("name"))
    genres     = nettoyer_valeur(row.get("genres"))
    platforms  = nettoyer_valeur(row.get("platforms"))
    tags       = nettoyer_valeur(row.get("tags"))
    metacritic = nettoyer_valeur(row.get("metacritic"))
    playtime   = nettoyer_valeur(row.get("playtime"))
    released   = nettoyer_valeur(row.get("released"))

    # Rating doit être un float valide
    try:
        rating = float(row.get("rating", 0))
        if math.isnan(rating):
            rating = 0.0
    except (ValueError, TypeError):
        rating = 0.0

    # Texte complet pour la recherche sémantique
    texte = (
        f"Jeu: {nom}. "
        f"Genres: {genres}. "
        f"Plateformes: {platforms}. "
        f"Tags: {tags}. "
        f"Note: {rating}/5. "
        f"Score Metacritic: {metacritic}. "
        f"Durée moyenne: {playtime} heures. "
        f"Sortie: {released}."
    )

    doc = Document(
        page_content=texte,
        metadata={
            "name":       nom,
            "genres":     genres,
            "platforms":  platforms,
            "rating":     rating,
            "metacritic": metacritic,
            "playtime":   playtime,
            "released":   released,
        }
    )
    documents.append(doc)

print(f"✅ {len(documents)} documents créés")

# ============================================
# INDEXER DANS ELASTICSEARCH PAR BATCH
# ============================================
print(f"⬆️  Indexation de {len(documents)} jeux...")

batch_size = 100
succes = 0
echecs = 0

for i in range(0, len(documents), batch_size):
    batch = documents[i:i + batch_size]

    try:
        vectorstore.add_documents(batch)
        succes += len(batch)
        print(
            f"   Batch {i//batch_size + 1}/"
            f"{(len(documents)-1)//batch_size + 1} indexé ✅"
        )

    except Exception as e:
        print(f"   ⚠️  Erreur batch {i//batch_size + 1} : {e}")

        # Réessayer document par document
        for doc in batch:
            try:
                vectorstore.add_documents([doc])
                succes += 1
            except Exception as e2:
                echecs += 1
                print(
                    f"   ❌ Ignoré : "
                    f"{doc.metadata.get('name', '?')} → {e2}"
                )

print(f"\n✅ Indexation terminée !")
print(f"   → {succes} jeux indexés avec succès")
print(f"   → {echecs} jeux ignorés")