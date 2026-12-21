"""Diagnostic des deux échecs restants du retrieval.

    python -m scripts.diagnose_retrieval

Pour chaque question en échec, on cherche le rang du chunk attendu parmi les
20 meilleurs chunks ANGLAIS, avec la question en français puis traduite en anglais.
  - Si la version anglaise le trouve bien mieux  -> cause : la langue de la question.
  - Si aucune version ne le trouve bien classé    -> cause : la qualité du chunk.
"""
from src.retriever import search_corpus

CASES = [
    {
        "fr": "Quelle pluviométrie faut-il pour avoir de hauts rendements d'olives ?",
        "en": "How much annual rainfall is required for high olive yields?",
        "expected": ("FAO_Crop_info_Olive_p2_c6",),
    },
    {
        "fr": "Quel est le coefficient cultural Kc de l'olivier ?",
        "en": "What is the crop coefficient Kc of olive trees?",
        "expected": ("FAO_Crop_info_Olive_p2_c6", "FAO_Crop_info_Olive_p3_c7",
                     "FAO_ID66_Olive_irrigation_p306"),
    },
]


def rank_of(question: str, expected: tuple) -> str:
    hits = search_corpus(question, k=20, where={"lang": "en"})
    for h in hits:
        if h["id"].startswith(expected):
            return f"rang {h['rank']:>2} (score {h['score']:.3f}, {h['id']})"
    return "absent du top-20"


def main():
    print("=== DIAGNOSTIC : rang du chunk attendu parmi les chunks anglais ===\n")
    for case in CASES:
        print(f"Question FR : {case['fr']}")
        print(f"   -> {rank_of(case['fr'], case['expected'])}")
        print(f"Question EN : {case['en']}")
        print(f"   -> {rank_of(case['en'], case['expected'])}\n")


if __name__ == "__main__":
    main()
