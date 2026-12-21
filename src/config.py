"""Configuration centralisée du projet Olive RAG Assistant.

Tous les paramètres du pipeline sont définis ici : un seul endroit à modifier
pour changer un modèle, la taille des chunks ou le Top-k.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# --- Chemins -----------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
SOURCES_FILE = DATA_DIR / "sources.json"
CHROMA_DIR = ROOT_DIR / "chroma_db"

# --- Secrets (lus depuis .env, jamais écrits dans le code) --------------------
load_dotenv(ROOT_DIR / ".env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- Étape 3 : chunking -------------------------------------------------------
CHUNK_SIZE = 800        # en caractères (~200 tokens, bien sous la limite de 512 du modèle)
CHUNK_OVERLAP = 120     # en caractères (15 %)
MIN_CHUNK_CHARS = 100   # un chunk plus court (titre isolé) est fusionné avec son voisin
MIN_LETTER_RATIO = 0.5  # un chunk avec moins de 50 % de lettres (axes de graphique) est écarté

# --- Étape 4 : embeddings -----------------------------------------------------
# Multilingue (FR/EN), 384 dimensions, 512 tokens max.
# Ce modèle exige les préfixes "query: " (question) et "passage: " (document).
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

# --- Étape 5 : vector store ---------------------------------------------------
COLLECTION_NAME = "olive_corpus"

# --- Étape 6 : retrieval ------------------------------------------------------
TOP_K = 4               # nombre de chunks récupérés par question
# Similarité cosinus minimale du meilleur chunk pour considérer que le corpus
# peut répondre. Calibré avec  python -m scripts.calibrate_threshold :
# à 0,80, aucune des 7 questions du corpus n'est rejetée (top-1 >= 0,838)
# et 3 questions hors corpus sur 5 sont détectées. Les autres cas reposent
# sur la consigne du prompt (étape 7).
MIN_SIMILARITY = 0.80
# Recherche équilibrée par langue : le modèle favorise les passages écrits dans
# la langue de la question (FR) au détriment des documents anglais de la FAO.
# On récupère donc TOP_K // 2 chunks en français et TOP_K // 2 en anglais.
BALANCE_LANGUAGES = True
CORPUS_LANGUAGES = ("fr", "en")

# --- Étape 8 : génération -----------------------------------------------------
# llama-3.3-70b-versatile a été retiré par Groq le 16 août 2026 ; Groq recommande
# openai/gpt-oss-120b comme remplaçant. C'est un modèle « de raisonnement » :
# il réfléchit avant de répondre (raisonnement non renvoyé, include_reasoning=False).
LLM_MODEL = "openai/gpt-oss-120b"
LLM_REASONING_EFFORT = "low"   # tâche simple (lire et reformuler) : peu de raisonnement suffit
LLM_TEMPERATURE = 0.5          # borne basse de la plage recommandée (0,5–0,7) pour ce modèle
LLM_MAX_TOKENS = 2000          # inclut le raisonnement : marge large pour ne pas tronquer la réponse
