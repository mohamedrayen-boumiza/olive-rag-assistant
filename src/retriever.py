"""Étape 6 — Retrieval : recherche des chunks les plus proches d'une question.

search_corpus() est volontairement une fonction autonome (entrée : une question,
sortie : une liste de résultats avec leurs sources). Plus tard, elle deviendra
directement l'outil « chercher dans la documentation » de l'agent.
"""
from functools import lru_cache

from src.config import BALANCE_LANGUAGES, CORPUS_LANGUAGES, MIN_SIMILARITY, TOP_K
from src.embeddings import embed_query
from src.vector_store import load_index


@lru_cache(maxsize=1)
def get_collection():
    """Charge l'index une seule fois pour toutes les questions."""
    return load_index()


def _query(vector: list[float], k: int, where: dict | None) -> list[dict]:
    """Interroge Chroma et convertit la réponse en liste de résultats."""
    results = get_collection().query(
        query_embeddings=[vector],
        n_results=k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"id": cid, "text": text, "metadata": meta, "score": round(1 - dist, 4)}
        for cid, text, meta, dist in zip(
            results["ids"][0], results["documents"][0],
            results["metadatas"][0], results["distances"][0])
    ]


def search_corpus(query: str, k: int = TOP_K, where: dict | None = None,
                  balance_languages: bool = BALANCE_LANGUAGES) -> list[dict]:
    """Retourne les k chunks les plus similaires à la question, triés par score.

    where             : filtre optionnel sur les métadonnées, ex. {"lang": "fr"}.
    balance_languages : si True (et sans filtre where), récupère k // n chunks
                        dans chaque langue du corpus, pour compenser le biais du
                        modèle en faveur de la langue de la question.
    Chaque résultat : {"id", "text", "metadata", "score", "rank"}
    où score = similarité cosinus (1 - distance cosinus de Chroma).
    """
    if not query or not query.strip():
        return []

    vector = embed_query(query).tolist()

    if balance_languages and where is None:
        per_lang = max(1, k // len(CORPUS_LANGUAGES))
        hits = []
        for lang in CORPUS_LANGUAGES:
            hits += _query(vector, per_lang, {"lang": lang})
    else:
        hits = _query(vector, k, where)

    hits.sort(key=lambda h: h["score"], reverse=True)
    for rank, hit in enumerate(hits, start=1):
        hit["rank"] = rank
    return hits


def is_relevant(hits: list[dict], min_similarity: float = MIN_SIMILARITY) -> bool:
    """Vrai si le meilleur chunk est assez proche de la question pour tenter une réponse."""
    return bool(hits) and hits[0]["score"] >= min_similarity


def format_source(meta: dict) -> str:
    """Référence lisible d'un chunk, ex. « FAO — Crop Information: Olive, p. 2 »."""
    return f"{meta['publisher']} — {meta['title']}, p. {meta['page']}"
