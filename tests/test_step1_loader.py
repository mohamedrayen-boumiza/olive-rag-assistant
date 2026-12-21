"""Étape 1 — Test du chargement des documents.

Lancer depuis la racine du projet :  python -m tests.test_step1_loader
Sortie à capturer pour la fiche : « liste des documents chargés ».
"""
from src.loader import load_documents


def main():
    print("=== ÉTAPE 1 : LOADING — documents chargés ===\n")
    documents = load_documents()

    header = f"{'Fichier':<42} {'Éditeur':<8} {'Langue':<7} {'Pages':>5}  {'Pages originales'}"
    print(header)
    print("-" * len(header))

    total_pages = 0
    for d in documents:
        first = 1 + d["page_offset"]
        last = d["n_pages"] + d["page_offset"]
        print(f"{d['file']:<42} {d['publisher']:<8} {d['lang']:<7} {d['n_pages']:>5}  p. {first}–{last}")
        total_pages += d["n_pages"]

    print("-" * len(header))
    print(f"Total : {len(documents)} documents, {total_pages} pages\n")

    # Vérifications automatiques
    assert 3 <= len(documents) <= 5, "Le cahier des charges impose 3 à 5 documents"
    assert 15 <= total_pages <= 40, "Le cahier des charges impose environ 15 à 40 pages"
    assert all(d["doc"].page_count > 0 for d in documents), "Un document est vide"
    print("[OK] Contraintes du cahier des charges respectées (3–5 documents, 15–40 pages)")

    for d in documents:
        d["doc"].close()


if __name__ == "__main__":
    main()
