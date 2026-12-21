"""Étape 7 — Test de la construction du prompt.

Lancer depuis la racine du projet :  python -m tests.test_step7_prompt
Sortie à capturer pour la fiche (Q13) : un extrait du prompt réellement envoyé.
"""
from src.prompt_builder import REFUSAL_MESSAGE, build_prompt
from src.retriever import search_corpus


def main():
    print("=== ÉTAPE 7 : CONTEXT AUGMENTATION ===\n")

    question = "Pourquoi le gaulage est-il déconseillé pour récolter les olives ?"
    hits = search_corpus(question)
    messages = build_prompt(question, hits)

    for m in messages:
        print(f"----- message « {m['role']} » ({len(m['content'])} caractères) -----")
        print(m["content"])
        print()

    total = sum(len(m["content"]) for m in messages)
    print(f"Taille totale du prompt : {total} caractères (~{total // 4} tokens)\n")

    # Vérifications automatiques
    system, user = messages[0]["content"], messages[1]["content"]
    assert [m["role"] for m in messages] == ["system", "user"], "Structure des messages incorrecte"
    assert REFUSAL_MESSAGE in system, "La consigne de refus est absente"
    assert question in user, "La question est absente du prompt"
    for i, hit in enumerate(hits, start=1):
        assert f"[{i}]" in user, f"Passage [{i}] non numéroté"
        assert f"p. {hit['metadata']['page']}" in user, f"Page du passage [{i}] absente"

    empty = build_prompt("Question sans contexte ?", [])
    assert "aucun passage pertinent" in empty[1]["content"], "Cas sans passage non géré"
    print("[OK] Rôles, consigne de refus, question, numérotation et sources présents")


if __name__ == "__main__":
    main()
