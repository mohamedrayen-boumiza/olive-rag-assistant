"""Étape 1 — Loading : chargement des fichiers du corpus.

Lit le manifeste data/sources.json, vérifie chaque fichier puis l'ouvre avec
PyMuPDF. Aucun texte n'est encore extrait : c'est le rôle de l'étape 2
(src/preprocessing.py).
"""
import json
from pathlib import Path

import pymupdf  # PyMuPDF

from src.config import DATA_DIR, SOURCES_FILE

REQUIRED_FIELDS = {"file", "title", "publisher", "lang", "page_offset", "url"}


def load_sources(sources_file: Path = SOURCES_FILE) -> list[dict]:
    """Lit le manifeste JSON et vérifie que chaque entrée est complète."""
    sources = json.loads(Path(sources_file).read_text(encoding="utf-8"))
    for entry in sources:
        missing = REQUIRED_FIELDS - entry.keys()
        if missing:
            raise ValueError(f"{entry.get('file', '?')} : champs manquants {missing}")
    return sources


def load_documents(data_dir: Path = DATA_DIR) -> list[dict]:
    """Charge chaque PDF déclaré dans sources.json.

    Retourne une liste de dictionnaires :
        {**métadonnées du manifeste, "path", "n_pages", "doc": pymupdf.Document}
    Le champ "doc" est le document ouvert, consommé par l'étape 2.
    """
    documents = []
    for source in load_sources():
        path = Path(data_dir) / source["file"]
        if not path.exists():
            raise FileNotFoundError(f"Fichier déclaré mais absent : {path}")
        if path.suffix.lower() != ".pdf":
            raise ValueError(f"Format non pris en charge : {path.name}")

        doc = pymupdf.open(path)
        if doc.is_encrypted:
            raise ValueError(f"PDF protégé, lecture impossible : {path.name}")

        documents.append({
            **source,
            "path": str(path),
            "n_pages": doc.page_count,
            "doc": doc,
        })
    return documents
