import os
from typing import Optional


def _get_env(name: str, default: Optional[str] = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


ES_URL = _get_env("ES_URL", "http://rag-elasticsearch:9200")
ES_INDEX = _get_env("ES_INDEX", "rag")
OLLAMA_URL = _get_env("OLLAMA_URL", "http://rag-ollama:11434")
OLLAMA_MODEL = _get_env("OLLAMA_MODEL", "llama3")
RAWG_API_KEY = os.getenv("RAWG_API_KEY", "")
GAMEAGENT_DB_PATH = _get_env("GAMEAGENT_DB_PATH", "data/gameagent.db")

# Tuning knobs for retrieval/indexing.
RETRIEVAL_K = int(_get_env("RETRIEVAL_K", "12"))
FINAL_RECOMMENDATIONS = int(_get_env("FINAL_RECOMMENDATIONS", "3"))
MAX_INDEX_DOCS = int(_get_env("MAX_INDEX_DOCS", "0"))
