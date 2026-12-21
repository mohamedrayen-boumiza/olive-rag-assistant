"""Étape 2 — Test du parsing et du nettoyage.

Lancer depuis la racine du projet :  python -m tests.test_step2_preprocessing
Sortie à capturer pour la fiche : « extrait de texte nettoyé ».
"""
import re

from src.loader import load_documents
from src.preprocessing import extract_pages, find_repeated_headers, preprocess_documents


def show(title, text, n=450):
    print(f"--- {title} ---")
    print(text[:n])
    print()


def main():
    print("=== ÉTAPE 2 : PARSING & PREPROCESSING ===\n")

    # 1. En-têtes détectés automatiquement, document par document
    raw_pages = extract_pages(load_documents())
    for source in sorted({p["source"] for p in raw_pages}):
        doc_pages = [p for p in raw_pages if p["source"] == source]
        print(f"En-têtes détectés dans {source} : {sorted(find_repeated_headers(doc_pages)) or 'aucun'}")
    print()

    # 2. Avant / après sur deux pages représentatives
    pages = preprocess_documents(load_documents())

    def find(source, page):
        raw = next(p for p in raw_pages if p["source"] == source and p["page"] == page)
        clean = next(p for p in pages if p["source"] == source and p["page"] == page)
        return raw["text"], clean["text"]

    raw, clean = find("FAO_ID66_Olive_irrigation.pdf", 300)
    show("FAO I&D66, p. 300 — AVANT", raw)
    show("FAO I&D66, p. 300 — APRÈS", clean)

    raw, clean = find("ONUDI_Guide_producteur_huile_olive.pdf", 7)
    show("ONUDI, p. 7 — AVANT", raw[200:700])
    show("ONUDI, p. 7 — APRÈS", clean[180:600])

    # 3. Statistiques et vérifications automatiques
    full = "\n".join(p["text"] for p in pages)
    raw_chars = sum(p["raw_chars"] for p in pages)
    print(f"Pages conservées : {len(pages)} / {len(raw_pages)}")
    print(f"Caractères : {raw_chars} bruts -> {len(full)} nettoyés "
          f"({100 * (raw_chars - len(full)) / raw_chars:.1f} % de bruit retiré)")

    assert "ﬁ" not in full and "ﬂ" not in full, "Il reste des ligatures"
    assert "CROP YIELD RESPONSE TO WATER" not in full, "Il reste des en-têtes"
    # "\w-\n\w" = lettre, tiret, retour à la ligne, lettre (vraie coupure de mot).
    # Un simple "-\n" ne suffit pas : les cellules vides du tableau Kc s'écrivent "-".
    assert not re.search(r"\w-\n\w", full), "Il reste des mots coupés"
    assert all(p["page"] >= 1 for p in pages)
    print("[OK] Ligatures, en-têtes et coupures supprimés")


if __name__ == "__main__":
    main()
