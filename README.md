# RAG

Ce TP consiste à créer un RAG avec Llama3, Langchain et ElasticSearch.
Llama tournera en local avec un serveur Ollama.

# Container Ollama

Se connecter au container:

```
./docker-connect-ollama.sh
```

Sous Windows PowerShell:
```
./docker-connect-ollama.ps1
```

Lancer Llama3.2 : 
```
ollama run llama3.2
```

# Container langchain (rag-langchain)
## Préparation de l'environnement

Se connecter au container langchain:

```
./docker-connect-langchain.sh
```

Sous Windows PowerShell:
```
./docker-connect-langchain.ps1
```
Initialiser l'environnement de développement:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```


## Indexation des documents dans ElasticSearch
Lancez l'indexation :
```
python3 esindex.py
```

Variables d'environnement utiles:
```
ES_URL=http://rag-elasticsearch:9200
ES_INDEX=rag
OLLAMA_URL=http://rag-ollama:11434
OLLAMA_MODEL=llama3.2
RAWG_API_KEY=<votre_cle_rawg>
MAX_INDEX_DOCS=0
GAMEAGENT_DB_PATH=/var/www/app/data/gameagent.db
```

## SQLite (logs conversation)
SQLite est active par defaut dans l'application.

- Fichier DB dans le conteneur: `/var/www/app/storage/gameagent.db`
- Persistance: volume Docker `sqlite-data`
- Tables creees automatiquement au demarrage: `conversations`, `messages`

## Chatbot
Lancez le chatbot CLI :
```
python3 main.py
```

Interface Streamlit :
```
streamlit run app.py
```