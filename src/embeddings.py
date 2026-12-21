"""Étape 4 — Embeddings : transformation des textes en vecteurs.

Modèle : intfloat/multilingual-e5-small (384 dimensions, 512 tokens max).
Ce modèle E5 est entraîné avec deux préfixes qu'il faut obligatoirement ajouter :
  - "passage: " devant chaque chunk du corpus ;
  - "query: "   devant chaque question de l'utilisateur.
Sans ces préfixes, la qualité du retrieval se dégrade.
"""
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL

PASSAGE_PREFIX = "passage: "
QUERY_PREFIX = "query: "


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = EMBEDDING_MODEL) -> SentenceTransformer:
    """Charge le modèle une seule fois (téléchargé au premier appel, puis mis en cache)."""
    return SentenceTransformer(model_name)


def embed_texts(texts: list[str], batch_size: int = 32,
                show_progress: bool = False) -> np.ndarray:
    """Vectorise des chunks du corpus. Retourne une matrice (n_textes, 384)."""
    model = get_embedding_model()
    return model.encode(
        [PASSAGE_PREFIX + t for t in texts],
        batch_size=batch_size,
        normalize_embeddings=True,   # vecteurs de norme 1 : similarité cosinus = produit scalaire
        show_progress_bar=show_progress,
        convert_to_numpy=True,
    )


def embed_query(query: str) -> np.ndarray:
    """Vectorise une question utilisateur. Retourne un vecteur (384,)."""
    model = get_embedding_model()
    return model.encode(
        QUERY_PREFIX + query,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


def count_tokens(texts: list[str]) -> list[int]:
    """Nombre de tokens de chaque chunk (préfixe compris), pour vérifier la limite du modèle."""
    tokenizer = get_embedding_model().tokenizer
    return [len(tokenizer.encode(PASSAGE_PREFIX + t)) for t in texts]
