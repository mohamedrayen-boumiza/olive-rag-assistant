"""Étape 8 — Test de bout en bout : les 5 tests T1 à T5 de la fiche-réponse.

Lancer depuis la racine du projet :  python -m tests.test_step8_generation
(Nécessite l'index et la clé GROQ_API_KEY dans .env.)
Les résultats sont aussi enregistrés dans tests/results_T1_T5.md pour remplir la fiche.
"""
from pathlib import Path

from src.config import LLM_MODEL
from src.rag_pipeline import answer_question

TESTS = [
    ("T1", "Réponse explicite (document FR)",
     "Pourquoi le gaulage est-il déconseillé pour récolter les olives ?"),
    ("T2", "Réponse explicite (document EN)",
     "L'olivier tolère-t-il la salinité du sol ?"),
    ("T3", "Réponse sur plusieurs passages",
     "Quels sont les avantages et les inconvénients des différentes méthodes de récolte des olives ?"),
    ("T4", "Reformulation de T1",
     "Est-ce que taper les branches avec un bâton pour faire tomber les olives abîme l'arbre ?"),
    ("T5", "Réponse absente du corpus",
     "Quel est le prix de l'huile d'olive en Tunisie cette année ?"),
    ("Bonus", "Cas difficile (retrieval interlangue)",
     "Quelle pluviométrie faut-il pour avoir de hauts rendements d'olives ?"),
]

RESULTS_FILE = Path(__file__).parent / "results_T1_T5.md"


def main():
    print(f"=== ÉTAPE 8 : GÉNÉRATION ({LLM_MODEL}) ===\n")
    report = [f"# Résultats des tests ({LLM_MODEL})\n"]

    for test_id, kind, question in TESTS:
        r = answer_question(question)
        retrieved = ", ".join(f"{h['id']} ({h['score']:.3f})" for h in r["hits"])
        cited = "; ".join(f"[{s['num']}] {s['label']}" for s in r["sources"]) or "aucune"

        print(f"===== {test_id} — {kind} =====")
        print(f"Question : {question}")
        print(f"Chunks récupérés : {retrieved}")
        print(f"Réponse ({r['duration_s']} s) :\n{r['answer']}")
        print(f"Sources citées : {cited}")
        if r["refused"]:
            print(f"Refus : {r['reason']}")
        if r["invalid_citations"]:
            print(f"!! Citations inventées : {r['invalid_citations']}")
        print()

        report += [f"## {test_id} — {kind}", f"**Question :** {question}",
                   f"**Chunks récupérés :** {retrieved}", f"**Réponse :**\n\n{r['answer']}",
                   f"**Sources citées :** {cited}",
                   f"**Refus :** {r['reason'] or 'non'}", ""]

        # Vérifications de structure (le contenu des réponses s'évalue à la lecture)
        assert r["answer"], f"{test_id} : réponse vide"
        assert not r["invalid_citations"], f"{test_id} : le LLM cite un passage inexistant"

    RESULTS_FILE.write_text("\n\n".join(report), encoding="utf-8")
    print(f"[OK] 6 questions traitées, aucune citation inventée. Résultats : {RESULTS_FILE}")


if __name__ == "__main__":
    main()
