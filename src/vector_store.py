"""Étape 5 — Indexing & Storage : stockage des vecteurs dans ChromaDB.

La base est persistante (dossier chroma_db/) : on la construit une fois avec
scripts/ingest.py, puis l'application la recharge sans recalculer les embeddings.
"""
import chromadb
from chromadb.api.models.Collection import Collection

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL
from src.embeddings import embed_texts

BATCH_SIZE = 64   # nombre de chunks insérés par appel à collection.add()


def get_client() -> chromadb.ClientAPI:
    """Ouvre (ou crée) la base Chroma persistante sur le disque."""
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def build_index(chunks: list[dict], reset: bool = True) -> Collection:
    """Vectorise les chunks et les enregistre dans la collection Chroma.

    reset=True supprime l'ancienne collection : chaque ingestion repart de zéro,
    ce qui évite les doublons et les chunks obsolètes.
    """
    client = get_client()
    if reset and COLLECTION_NAME in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME,
        configuration={"hnsw": {"space": "cosine"}},   # index HNSW, distance cosinus
        embedding_function=None,                        # on fournit nos propres vecteurs
        metadata={"embedding_model": EMBEDDING_MODEL},  # traçabilité du modèle utilisé
    )

    vectors = embed_texts([c["text"] for c in chunks], show_progress=True)

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        collection.add(
            ids=[c["id"] for c in batch],
            embeddings=vectors[start:start + BATCH_SIZE].tolist(),
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
        )
    return collection


def load_index() -> Collection:
    """Recharge la collection existante, avec un message clair si elle n'existe pas."""
    client = get_client()
    try:
        collection = client.get_collection(COLLECTION_NAME)
    except Exception as exc:
        raise RuntimeError(
            "Index introuvable : lancez d'abord  python -m scripts.ingest"
        ) from exc

    model = collection.metadata.get("embedding_model")
    if model != EMBEDDING_MODEL:
        raise RuntimeError(
            f"L'index a été construit avec '{model}' mais la config utilise "
            f"'{EMBEDDING_MODEL}' : relancez  python -m scripts.ingest"
        )
    return collection


def index_info(collection: Collection) -> dict:
    """Résumé de l'index pour la fiche : nombre de vecteurs, dimension, type d'index."""
    sample = collection.get(limit=1, include=["embeddings"])
    dim = len(sample["embeddings"][0]) if collection.count() else 0
    hnsw = collection.configuration.get("hnsw", {})
    return {
        "collection": collection.name,
        "vectors": collection.count(),
        "dimension": dim,
        "index": "HNSW",
        "distance": hnsw.get("space"),
        "embedding_model": collection.metadata.get("embedding_model"),
        "path": str(CHROMA_DIR),
    }
