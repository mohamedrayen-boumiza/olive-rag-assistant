"""Étape 6 — Test du retrieval.

Lancer depuis la racine du projet :  python -m tests.test_step6_retriever
(L'index doit exister : python -m scripts.ingest)
Sortie à capturer pour la fiche : « question + Top-k chunks récupérés, avec leurs sources ».
"""
from src.config import MIN_SIMILARITY, TOP_K
from src.retriever import format_source, is_relevant, search_corpus


def show(question: str):
    hits = search_corpus(question)
    print(f"Question : {question}")
    print(f"Top-{TOP_K} chunks récupérés :")
    for h in hits:
        print(f"  [{h['rank']}] score={h['score']:.3f} | {format_source(h['metadata'])} | {h['id']}")
        print(f"      {h['text'][:160].replace(chr(10), ' ')}...")
    verdict = "le corpus peut répondre" if is_relevant(hits) else "HORS CORPUS (score trop faible)"
    print(f"  -> Meilleur score {hits[0]['score']:.3f} vs seuil {MIN_SIMILARITY} : {verdict}\n")
    return hits


def main():
    print("=== ÉTAPE 6 : RETRIEVAL ===\n")

    # 1. Question dont la réponse est explicitement dans le corpus (test T1)
    hits = show("Quelle pluviométrie faut-il pour avoir de hauts rendements d'olives ?")
    assert len(hits) == TOP_K, "Nombre de résultats différent de TOP_K"
    assert all(hits[i]["score"] >= hits[i + 1]["score"] for i in range(len(hits) - 1)), \
        "Résultats non triés par score"
    assert {"source", "page", "url"} <= hits[0]["metadata"].keys(), "Métadonnées manquantes"

    # 2. Filtre sur les métadonnées (utile plus tard pour l'agent)
    fr_hits = search_corpus("récolte des olives", where={"lang": "fr"})
    assert all(h["metadata"]["lang"] == "fr" for h in fr_hits), "Le filtre where ne fonctionne pas"
    print(f"Filtre where={{'lang': 'fr'}} : {len(fr_hits)} résultats, tous en français\n")

    # 3. Question hors corpus (test T5)
    show("Quel est le prix de l'huile d'olive en Tunisie cette année ?")

    # 4. Question vide
    assert search_corpus("   ") == [], "Une question vide doit renvoyer une liste vide"
    print("[OK] Tri, Top-k, métadonnées, filtre et question vide validés")


if __name__ == "__main__":
    main()
