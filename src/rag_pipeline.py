"""Pipeline de question-réponse : enchaîne les étapes 6 (retrieval), 7 (prompt) et 8 (LLM).

C'est la seule fonction que l'interface Streamlit appelle : answer_question().
"""
import re
import time

from src.config import TOP_K
from src.generator import generate_answer
from src.prompt_builder import REFUSAL_MESSAGE, build_prompt
from src.retriever import format_source, is_relevant, search_corpus

# Crochets droits [1] ou crochets « lenticulaires » 【1】 : gpt-oss utilise parfois
# ce second format, propre à ses données d'entraînement.
CITATION_PATTERN = re.compile(r"[\[【](\d+)[\]】]")


def normalize_citations(answer: str) -> str:
    """Uniformise les citations au format [n] pour l'affichage."""
    return re.sub(r"【(\d+)】", r"[\1]", answer)


def extract_citations(answer: str, hits: list[dict]) -> tuple[list[dict], list[int]]:
    """Associe les citations [n] de la réponse aux passages réellement fournis.

    Retourne (sources citées, numéros invalides). Un numéro invalide, par exemple [7]
    alors que 4 passages ont été fournis, signale une citation inventée par le LLM.
    """
    numbers = sorted({int(n) for n in CITATION_PATTERN.findall(answer)})
    valid = [n for n in numbers if 1 <= n <= len(hits)]
    invalid = [n for n in numbers if n not in valid]
    sources = []
    for n in valid:
        meta = hits[n - 1]["metadata"]
        sources.append({
            "num": n,
            "label": format_source(meta),
            "url": meta["url"],
            "page": meta["page"],
            "chunk_id": hits[n - 1]["id"],
        })
    return sources, invalid


def answer_question(question: str, k: int = TOP_K) -> dict:
    """Répond à une question à partir du corpus.

    Retourne un dictionnaire :
      question, answer, sources (citées), hits (Top-k récupérés),
      refused (bool), reason, invalid_citations, duration_s
    """
    start = time.perf_counter()
    result = {"question": question, "answer": "", "sources": [], "hits": [],
              "refused": False, "reason": "", "invalid_citations": []}

    # Étape 6 : retrieval
    hits = search_corpus(question, k=k)
    result["hits"] = hits

    # Garde-fou n° 1 : aucun passage assez proche -> refus sans appeler le LLM
    if not is_relevant(hits):
        best = hits[0]["score"] if hits else 0.0
        result.update(answer=REFUSAL_MESSAGE, refused=True,
                      reason=f"score du meilleur passage trop faible ({best:.3f})")
    else:
        # Étapes 7 et 8 : prompt puis génération
        answer = normalize_citations(generate_answer(build_prompt(question, hits)))
        sources, invalid = extract_citations(answer, hits)
        result.update(answer=answer, sources=sources, invalid_citations=invalid)

        # Garde-fou n° 2 : le LLM a appliqué la consigne de refus du prompt
        if answer.startswith(REFUSAL_MESSAGE[:40]):
            result.update(refused=True, sources=[],
                          reason="le LLM n'a pas trouvé la réponse dans les passages")

    result["duration_s"] = round(time.perf_counter() - start, 2)
    return result
