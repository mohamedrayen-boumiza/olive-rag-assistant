"""Ingestion complète du corpus : étapes 1 à 5.

À lancer une fois (et après toute modification du corpus ou des paramètres) :
    python -m scripts.ingest
"""
import time

from src.chunker import chunk_documents
from src.loader import load_documents
from src.preprocessing import preprocess_documents
from src.vector_store import build_index, index_info


def run_ingestion():
    t0 = time.perf_counter()

    documents = load_documents()
    print(f"[1] Loading        : {len(documents)} documents")

    pages = preprocess_documents(documents)
    print(f"[2] Preprocessing  : {len(pages)} pages nettoyées")

    chunks = chunk_documents(pages)
    print(f"[3] Chunking       : {len(chunks)} chunks")

    print("[4-5] Embeddings + indexation...")
    collection = build_index(chunks)

    info = index_info(collection)
    print(f"\nIndex construit en {time.perf_counter() - t0:.1f} s :")
    for key, value in info.items():
        print(f"  {key:<16}: {value}")
    return collection


if __name__ == "__main__":
    run_ingestion()
