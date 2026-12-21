"""Étape 3 — Chunking & Metadata : découpage du texte en segments indexables.

Chaque page nettoyée est découpée séparément : un chunk n'est jamais à cheval
sur deux pages, ce qui garantit un numéro de page exact dans les citations.
"""
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS, MIN_LETTER_RATIO

# Ordre de priorité des coupures : paragraphe > ligne > phrase > mot > caractère
SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def get_splitter(chunk_size: int = CHUNK_SIZE,
                 chunk_overlap: int = CHUNK_OVERLAP) -> RecursiveCharacterTextSplitter:
    """Crée le découpeur récursif."""
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=SEPARATORS,
        keep_separator="end",   # le "." reste à la fin de la phrase, pas au début du chunk suivant
    )


def _merge_small_chunks(chunks: list[str], min_chars: int = MIN_CHUNK_CHARS) -> list[str]:
    """Fusionne les chunks trop courts (ex. un titre isolé) avec le chunk suivant,
    ou avec le précédent s'il s'agit du dernier chunk de la page."""
    merged: list[str] = []
    carry = ""
    for chunk in chunks:
        chunk = (carry + "\n" + chunk).strip() if carry else chunk
        carry = ""
        if len(chunk) < min_chars:
            carry = chunk
        else:
            merged.append(chunk)
    if carry:
        if merged:
            merged[-1] = merged[-1] + "\n" + carry
        else:
            merged.append(carry)
    return merged


def _is_noise(chunk: str, min_ratio: float = MIN_LETTER_RATIO) -> bool:
    """Vrai si le chunk contient surtout des chiffres et symboles (axes de graphiques)."""
    visible = [c for c in chunk if not c.isspace()]
    if not visible:
        return True
    return sum(c.isalpha() for c in visible) / len(visible) < min_ratio


def chunk_documents(pages: list[dict],
                    chunk_size: int = CHUNK_SIZE,
                    chunk_overlap: int = CHUNK_OVERLAP) -> list[dict]:
    """Découpe chaque page en chunks et attache les métadonnées.

    Retourne une liste de dictionnaires {"id", "text", "metadata"}.
    """
    splitter = get_splitter(chunk_size, chunk_overlap)
    chunks = []
    counter: dict[str, int] = {}   # numérotation des chunks par document

    for page in pages:
        pieces = _merge_small_chunks(splitter.split_text(page["text"]))
        for piece in pieces:
            if _is_noise(piece):
                continue
            source = page["source"]
            idx = counter.get(source, 0)
            counter[source] = idx + 1
            chunks.append({
                "id": f"{Path(source).stem}_p{page['page']}_c{idx}",
                "text": piece,
                "metadata": {
                    "source": source,
                    "title": page["title"],
                    "publisher": page["publisher"],
                    "lang": page["lang"],
                    "url": page["url"],
                    "page": page["page"],
                    "chunk_index": idx,
                    "n_chars": len(piece),
                },
            })
    return chunks
