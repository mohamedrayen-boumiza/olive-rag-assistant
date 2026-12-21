"""Étape 3 — Test du découpage en chunks.

Lancer depuis la racine du projet :  python -m tests.test_step3_chunker
Sortie à capturer pour la fiche : « exemple de 2 chunks avec leurs métadonnées ».
"""
import json
import statistics
from collections import Counter

from src.chunker import chunk_documents
from src.config import CHUNK_OVERLAP, CHUNK_SIZE
from src.loader import load_documents
from src.preprocessing import preprocess_documents


def main():
    print("=== ÉTAPE 3 : CHUNKING & METADATA ===\n")
    pages = preprocess_documents(load_documents())
    chunks = chunk_documents(pages)

    # 1. Statistiques globales
    sizes = [c["metadata"]["n_chars"] for c in chunks]
    print(f"Paramètres : chunk_size={CHUNK_SIZE}, chunk_overlap={CHUNK_OVERLAP}")
    print(f"{len(pages)} pages -> {len(chunks)} chunks")
    print(f"Taille (caractères) : min={min(sizes)}, moyenne={statistics.mean(sizes):.0f}, max={max(sizes)}")
    for source, n in Counter(c["metadata"]["source"] for c in chunks).items():
        print(f"  - {source} : {n} chunks")
    print()

    # 2. Deux chunks consécutifs avec leurs métadonnées (capture pour la fiche)
    sample = [c for c in chunks if c["metadata"]["source"] == "FAO_Crop_info_Olive.pdf"][2:4]
    for c in sample:
        print(f"--- Chunk {c['id']} ---")
        print(json.dumps(c["metadata"], ensure_ascii=False, indent=2))
        print(f"Texte : {c['text'][:300]}...\n")

    # 3. Chevauchement : il n'apparaît que lorsqu'un long paragraphe a dû être coupé
    def shared(a: str, b: str) -> int:
        """Longueur du texte commun entre la fin de a et le début de b."""
        for k in range(min(len(a), len(b), 300), 15, -1):
            if a.endswith(b[:k]):
                return k
        return 0

    pairs = [(a, b) for a, b in zip(chunks, chunks[1:])
             if a["metadata"]["source"] == b["metadata"]["source"]
             and a["metadata"]["page"] == b["metadata"]["page"]]
    overlapping = [(a, b, shared(a["text"], b["text"])) for a, b in pairs]
    overlapping = [x for x in overlapping if x[2] > 0]
    print(f"--- Chevauchement : {len(overlapping)} paires sur {len(pairs)} partagent du texte ---")
    a, b, k = next(x for x in overlapping if x[0]["id"] == "FAO_ID66_Olive_irrigation_p300_c3")
    print(f"Fin de {a['id']}   : ...{a['text'][-k:]}")
    print(f"Début de {b['id']} : {b['text'][:k]}...")
    print(f"Texte commun : {k} caractères\n")

    # 4. Vérifications automatiques
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids)), "Identifiants de chunks en double"
    assert all(len(c["text"]) <= CHUNK_SIZE + 150 for c in chunks), "Chunk trop long"
    assert not any(c["text"].startswith(".") for c in chunks), "Chunk commençant par un point"
    required = {"source", "title", "lang", "url", "page", "chunk_index"}
    assert all(required <= c["metadata"].keys() for c in chunks), "Métadonnées incomplètes"
    print("[OK] Identifiants uniques, tailles correctes, métadonnées complètes")


if __name__ == "__main__":
    main()
