"""Étape 2 — Parsing & Preprocessing : extraction et nettoyage du texte.

Problèmes réels observés dans le corpus (et traités ici) :
  - en-têtes et numéros de page répétés en haut de page
    ("CROP YIELD RESPONSE TO WATER / 300", "OLIVE / 303", " 7") ;
  - ligatures typographiques ("deﬁcit" au lieu de "deficit") ;
  - texte justifié éclaté en un mot par ligne ("organisées \\ndes \\nproducteurs") ;
  - lettrine séparée du mot ("O\\nlive" au lieu de "Olive") ;
  - mots composés coupés en fin de ligne ("fully-\\nirrigated") ;
  - puces converties en caractères parasites ("¾", "•") et espaces insécables.
"""
import re
import unicodedata
from collections import Counter

HEADER_ZONE = 3          # nombre de lignes examinées en haut de chaque page
HEADER_MIN_RATIO = 0.3   # une ligne présente en haut de >= 30 % des pages = en-tête
MIN_PAGE_CHARS = 30      # en dessous, la page est jugée vide après nettoyage
# Titre d'une section bibliographique : tout ce qui suit est retiré du document
REFERENCES_HEADING = re.compile(r"(?m)^(REFERENCES|BIBLIOGRAPHY|RÉFÉRENCES|BIBLIOGRAPHIE)\s*$")


# --------------------------------------------------------------------------
# 1. Parsing : extraction du texte brut page par page
# --------------------------------------------------------------------------
def extract_pages(documents: list[dict]) -> list[dict]:
    """Extrait le texte brut de chaque page avec PyMuPDF.

    Retourne une entrée par page, avec le numéro de page ORIGINAL
    (page du PDF + page_offset) pour des citations fidèles à la source.
    """
    pages = []
    for d in documents:
        for i, page in enumerate(d["doc"]):
            pages.append({
                "text": page.get_text(),
                "source": d["file"],
                "title": d["title"],
                "publisher": d["publisher"],
                "lang": d["lang"],
                "url": d["url"],
                "pdf_page": i + 1,
                "page": i + 1 + d["page_offset"],
            })
        d["doc"].close()
    return pages


# --------------------------------------------------------------------------
# 2. Détection automatique des en-têtes répétés
# --------------------------------------------------------------------------
def _top_lines(text: str, n: int = HEADER_ZONE) -> list[str]:
    """Renvoie les n premières lignes non vides d'une page."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return lines[:n]


def find_repeated_headers(pages: list[dict]) -> set[str]:
    """Repère les lignes qui reviennent en haut de nombreuses pages d'un document."""
    counts = Counter()
    for p in pages:
        counts.update(set(_top_lines(p["text"])))
    threshold = max(2, HEADER_MIN_RATIO * len(pages))
    return {line for line, c in counts.items() if c >= threshold}


# --------------------------------------------------------------------------
# 3. Nettoyage d'un texte
# --------------------------------------------------------------------------
def clean_text(text: str, headers: set[str] = frozenset()) -> str:
    """Nettoie le texte brut d'une page."""
    # a) Puces parasites (avant NFKC, qui transformerait "¾" en "3⁄4")
    text = text.replace("¾", "-").replace("•", "-")

    # b) Normalisation Unicode : ligatures "ﬁ" -> "fi", espaces insécables -> espaces
    text = unicodedata.normalize("NFKC", text)

    # c) Suppression des en-têtes et numéros de page en haut de page
    lines = [l.strip() for l in text.split("\n")]
    cleaned, top_seen = [], 0
    for line in lines:
        if line and top_seen < HEADER_ZONE:
            top_seen += 1
            if line in headers or line.isdigit():
                continue
        cleaned.append(line)
    text = "\n".join(cleaned)

    # d) Lettrine : "O\nlive" -> "Olive"
    text = re.sub(r"(?m)^([A-Z])\n([a-z]+)", r"\1\2", text)

    # e) Mot composé coupé en fin de ligne : "fully-\nirrigated" -> "fully-irrigated"
    text = re.sub(r"(\w)-\n(\w)", r"\1-\2", text)

    # f) Reconstruction des paragraphes :
    #    on garde le saut de ligne après une fin de phrase, un titre ou une ligne vide,
    #    sinon on recolle la ligne à la suivante (texte justifié éclaté).
    out = []
    for line in text.split("\n"):
        if not line:
            out.append("\n")
        elif line.isupper() and len(line) > 3:          # titre en majuscules
            out.append(f"\n{line}\n")
        elif line.endswith((".", ":", ";", "?", "!")):
            out.append(line + "\n")
        else:
            out.append(line + " ")
    text = "".join(out)

    # g) Espaces : un seul espace, au plus une ligne vide entre paragraphes
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# --------------------------------------------------------------------------
# 4. Pipeline complet de l'étape 2
# --------------------------------------------------------------------------
def strip_references(text: str) -> tuple[str, bool]:
    """Coupe le texte au titre de la bibliographie.

    Retourne (texte conservé, True si une bibliographie a été trouvée).
    Les références (auteurs, revues, DOI) ne répondent à aucune question mais
    occupent des places dans les résultats du retrieval.
    """
    match = REFERENCES_HEADING.search(text)
    if match:
        return text[:match.start()].strip(), True
    return text, False


def preprocess_documents(documents: list[dict]) -> list[dict]:
    """Extrait puis nettoie toutes les pages ; retire la bibliographie et les pages vides."""
    pages = extract_pages(documents)

    by_source: dict[str, list[dict]] = {}
    for p in pages:
        by_source.setdefault(p["source"], []).append(p)

    result = []
    for source, doc_pages in by_source.items():
        headers = find_repeated_headers(doc_pages)
        in_references = False
        for p in doc_pages:
            if in_references:          # pages situées après le titre « REFERENCES »
                continue
            text = clean_text(p["text"], headers)
            text, in_references = strip_references(text)
            if len(text) >= MIN_PAGE_CHARS:
                result.append({**p, "text": text, "raw_chars": len(p["text"])})
    return result
