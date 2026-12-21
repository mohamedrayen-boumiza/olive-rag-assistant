"""Étape 0 — Vérifie la configuration du projet.

Lancer depuis la racine du projet :  python -m tests.test_step0_setup
"""
import json

from src import config


def main():
    print("=== ÉTAPE 0 : VÉRIFICATION DE LA CONFIGURATION ===\n")

    # 1. Dossier data et manifeste des sources
    assert config.DATA_DIR.exists(), f"Dossier introuvable : {config.DATA_DIR}"
    assert config.SOURCES_FILE.exists(), "data/sources.json introuvable"
    sources = json.loads(config.SOURCES_FILE.read_text(encoding="utf-8"))
    print(f"[OK] sources.json : {len(sources)} documents déclarés")

    # 2. Chaque document déclaré existe bien dans data/
    for s in sources:
        path = config.DATA_DIR / s["file"]
        assert path.exists(), f"Fichier manquant : {path.name}"
        print(f"     - {s['file']}  ({s['lang']}, décalage de page = {s['page_offset']})")

    # 3. Aucun PDF présent sans être déclaré
    pdfs = {p.name for p in config.DATA_DIR.glob("*.pdf")}
    undeclared = pdfs - {s["file"] for s in sources}
    assert not undeclared, f"PDF non déclarés dans sources.json : {undeclared}"
    print("[OK] Tous les PDF de data/ sont déclarés")

    # 4. Paramètres
    print(f"\n[OK] CHUNK_SIZE={config.CHUNK_SIZE}, CHUNK_OVERLAP={config.CHUNK_OVERLAP}, "
          f"TOP_K={config.TOP_K}")
    print(f"[OK] Embeddings : {config.EMBEDDING_MODEL}")
    print(f"[OK] LLM        : {config.LLM_MODEL}")

    # 5. Clé API (affichée masquée, jamais en clair)
    key = config.GROQ_API_KEY
    if key and key != "votre_cle_groq_ici":
        print(f"[OK] GROQ_API_KEY chargée : {key[:4]}...{key[-4:]}")
    else:
        print("[!!] GROQ_API_KEY absente : créez le fichier .env (nécessaire à l'étape 8)")

    print("\nÉtape 0 terminée.")


if __name__ == "__main__":
    main()
