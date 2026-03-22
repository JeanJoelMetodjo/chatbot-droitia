from pathlib import Path
from dotenv import load_dotenv
import os

# Chargement des variables d'environnement (.env)
load_dotenv()

# ─── Chemins ──────────────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).resolve().parent
DATA_DIR        = BASE_DIR / "data"
FAISS_INDEX_DIR = BASE_DIR / "faiss_index"

# ─── Mistral ──────────────────────────────────────────────────────────────────
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL   = "mistral-medium-latest"  # ou "mistral-small-latest" (moins cher)

# ─── Embeddings ───────────────────────────────────────────────────────────────
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# ─── Découpage des textes ─────────────────────────────────────────────────────
CHUNK_SIZE    = 800
CHUNK_OVERLAP = 150

# ─── Recherche FAISS ──────────────────────────────────────────────────────────
TOP_K_RESULTS = 4   # Nombre de chunks retournés par la recherche

# ─── API ──────────────────────────────────────────────────────────────────────
API_HOST = "0.0.0.0"
# API_PORT = 8001
API_PORT = int(os.getenv("PORT", 8001))