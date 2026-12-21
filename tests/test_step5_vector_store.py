"""Étape 5 — Test de l'indexation et de la persistance.

Lancer depuis la racine du projet :  python -m tests.test_step5_vector_store
Sortie à capturer pour la fiche : « résultat d'indexation (nombre de vecteurs, dimension) ».
"""
import json

from scripts.ingest import run_ingestion
from src.vector_store import index_info, load_index


def main():
    print("=== ÉTAPE 5 : INDEXING & STORAGE ===\n")

    # 1. Construction de l'index (étapes 1 à 5)
    built = run_ingestion()
    n_built = built.count()

    # 2. Persistance : on recharge la base depuis le disque, comme le fera l'application
    print("\n--- Rechargement depuis le disque ---")
    collection = load_index()
    info = index_info(collection)
    print(json.dumps(info, ensure_ascii=False, indent=2))

    # 3. Lecture d'un chunk stocké avec ses métadonnées
    item = collection.get(ids=["FAO_Crop_info_Olive_p2_c6"], include=["documents", "metadatas"])
    assert item["ids"], "Chunk de démonstration introuvable"
    print(f"\n--- Contenu stocké pour {item['ids'][0]} ---")
    print(json.dumps(item["metadatas"][0], ensure_ascii=False, indent=2))
    print(f"Texte : {item['documents'][0][:250]}...")

    # 4. Vérifications automatiques
    assert info["vectors"] == n_built > 0, "Le nombre de vecteurs rechargés est incorrect"
    assert info["dimension"] == 384, "Dimension inattendue"
    assert info["distance"] == "cosine", "La distance doit être cosinus"
    print(f"\n[OK] {info['vectors']} vecteurs de dimension {info['dimension']} indexés et rechargés")


if __name__ == "__main__":
    main()
