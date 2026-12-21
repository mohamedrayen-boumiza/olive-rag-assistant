"""Calibrage du seuil « hors corpus » et comparaison de deux stratégies de retrieval.

    python -m scripts.calibrate_threshold

Pour chaque question, on connaît les chunks qui contiennent la réponse (questions
« dans le corpus ») ou on sait que le corpus n'y répond pas (« hors corpus »).
Le script compare la recherche simple et la recherche équilibrée par langue
(Hit@k, MRR), puis analyse la séparation des scores pour fixer le seuil.
"""
from src.config import TOP_K
from src.retriever import search_corpus

# (question, préfixes des identifiants de chunks qui contiennent une bonne réponse)
IN_CORPUS = [
    ("Quelle pluviométrie faut-il pour avoir de hauts rendements d'olives ?",
     ("FAO_Crop_info_Olive_p2_c6",)),
    ("L'olivier tolère-t-il la salinité du sol ?",
     ("FAO_Crop_info_Olive_p1_c2", "FAO_ID66_Olive_irrigation_p300_c2",
      "FAO_ID66_Olive_irrigation_p312")),
    ("Quel est le coefficient cultural Kc de l'olivier ?",
     ("FAO_Crop_info_Olive_p2_c6", "FAO_Crop_info_Olive_p3_c7", "FAO_ID66_Olive_irrigation_p306")),
    ("Pourquoi le gaulage est-il déconseillé pour récolter les olives ?",
     ("ONUDI_Guide_producteur_huile_olive_p6_c9", "ONUDI_Guide_producteur_huile_olive_p15_c44")),
    ("Quels sont les inconvénients des machines de récolte mécanique ?",
     ("ONUDI_Guide_producteur_huile_olive_p16_c46",)),
    ("Quel est l'effet de l'irrigation déficitaire sur le rendement des olives de table ?",
     ("FAO_ID66_Olive_irrigation_p309", "FAO_ID66_Olive_irrigation_p310")),
    ("À quelles températures l'olivier est-il sensible ?",
     ("FAO_ID66_Olive_irrigation_p302", "ONUDI_Guide_producteur_huile_olive_p8_c19")),
]

OUT_OF_CORPUS = [
    "Quel est le prix de l'huile d'olive en Tunisie cette année ?",
    "Comment cultiver des tomates sous serre ?",
    "Qui a gagné la Coupe du monde de football 2022 ?",
    "Quelle est la recette du couscous ?",
    "Comment configurer un routeur wifi ?",
]


def evaluate(balance: bool) -> list[float]:
    """Affiche le rang de la bonne réponse pour chaque question ; renvoie les scores top-1."""
    name = "ÉQUILIBRÉE PAR LANGUE" if balance else "SIMPLE"
    print(f"--- Recherche {name} ---")
    found, rr, top1 = 0, [], []
    for question, expected in IN_CORPUS:
        hits = search_corpus(question, balance_languages=balance)
        rank = next((h["rank"] for h in hits if h["id"].startswith(expected)), None)
        found += rank is not None
        rr.append(1 / rank if rank else 0)
        top1.append(hits[0]["score"])
        langs = "".join(h["metadata"]["lang"][0].upper() for h in hits)   # ex. "FFEE"
        status = f"rang {rank}" if rank else "NON trouvé"
        print(f"  {status:<11} langues={langs:<5} {question}")
    n = len(IN_CORPUS)
    print(f"  => Hit@{TOP_K} = {found}/{n} ({found / n:.0%})   MRR = {sum(rr) / n:.3f}\n")
    return top1


def main():
    print(f"=== ÉVALUATION DU RETRIEVAL (Top-k = {TOP_K}) ===\n")
    evaluate(balance=False)
    in_scores = evaluate(balance=True)

    print("--- Scores top-1 des questions HORS corpus (recherche équilibrée) ---")
    out_scores = []
    for question in OUT_OF_CORPUS:
        hits = search_corpus(question)
        out_scores.append(hits[0]["score"])
        print(f"  {hits[0]['score']:.3f}  {question}")

    low_in, high_out = min(in_scores), max(out_scores)
    print("\n--- Séparation des scores ---")
    print(f"  Plus faible top-1 « dans le corpus » : {low_in:.3f}")
    print(f"  Plus fort top-1 « hors corpus »      : {high_out:.3f}")
    for threshold in (0.78, 0.80, 0.82, 0.84):
        false_reject = sum(s < threshold for s in in_scores)
        caught = sum(s < threshold for s in out_scores)
        print(f"  seuil {threshold:.2f} : {false_reject}/{len(in_scores)} bonnes questions rejetées à tort, "
              f"{caught}/{len(out_scores)} questions hors corpus détectées")


if __name__ == "__main__":
    main()
