"""Étape 4 — Test des embeddings.

Lancer depuis la racine du projet :  python -m tests.test_step4_embeddings
(La première exécution télécharge le modèle, environ 470 Mo.)
"""
import time

import numpy as np

from src.chunker import chunk_documents
from src.embeddings import count_tokens, embed_query, embed_texts, get_embedding_model
from src.loader import load_documents
from src.preprocessing import preprocess_documents


def main():
    print("=== ÉTAPE 4 : EMBEDDINGS ===\n")

    # 1. Caractéristiques du modèle
    model = get_embedding_model()
    # Nouveau nom de la méthode dans les versions récentes, ancien nom en repli
    get_dim = getattr(model, "get_embedding_dimension", None) or model.get_sentence_embedding_dimension
    dim = get_dim()
    print(f"Modèle          : intfloat/multilingual-e5-small")
    print(f"Dimension       : {dim}")
    print(f"Tokens maximum  : {model.max_seq_length}\n")

    # 2. Vérification : aucun chunk ne dépasse la limite de tokens
    chunks = chunk_documents(preprocess_documents(load_documents()))
    texts = [c["text"] for c in chunks]
    tokens = count_tokens(texts)
    truncated = sum(t > model.max_seq_length for t in tokens)
    print(f"Tokens par chunk : min={min(tokens)}, moyenne={np.mean(tokens):.0f}, max={max(tokens)}")
    print(f"Chunks tronqués  : {truncated} / {len(chunks)}\n")

    # 3. Vectorisation de tout le corpus
    start = time.perf_counter()
    vectors = embed_texts(texts, show_progress=True)
    elapsed = time.perf_counter() - start
    norms = np.linalg.norm(vectors, axis=1)
    print(f"\nMatrice d'embeddings : {vectors.shape}  (calculée en {elapsed:.1f} s)")
    print(f"Norme des vecteurs   : min={norms.min():.4f}, max={norms.max():.4f}")
    print(f"Premières valeurs du vecteur de {chunks[0]['id']} :")
    print(f"  {np.round(vectors[0][:8], 4)} ...\n")

    # 4. Démonstration : question en français, passages en anglais et en français
    question = "Quelle quantité de pluie faut-il pour avoir de hauts rendements d'olives ?"
    passages = {
        "EN pertinent  ": "Olive trees are commonly grown without irrigation in areas with an annual "
                          "rainfall of 400 to 600 mm. For high yields, 600 to 800 mm are required.",
        "EN hors sujet ": "Early pruning is not essential but is often practised to give the tree "
                          "a suitable shape for harvesting.",
        "FR hors sujet ": "Les olives doivent être transportées dans des caisses aérées pour "
                          "limiter leur échauffement avant la trituration.",
    }
    q = embed_query(question)
    p = embed_texts(list(passages.values()))
    scores = p @ q   # vecteurs normalisés : produit scalaire = similarité cosinus

    print(f"Question (FR) : {question}")
    for (label, text), s in sorted(zip(passages.items(), scores), key=lambda x: -x[1]):
        print(f"  {s:.3f}  {label} {text[:70]}...")
    print()

    # 5. Vérifications automatiques
    assert vectors.shape == (len(chunks), dim), "Dimensions inattendues"
    assert np.allclose(norms, 1.0, atol=1e-3), "Vecteurs non normalisés"
    assert truncated == 0, "Des chunks dépassent la limite de tokens du modèle"
    assert scores[0] == scores.max(), "Le passage pertinent n'est pas le plus proche"
    print("[OK] Dimensions, normalisation, limite de tokens et recherche multilingue validées")


if __name__ == "__main__":
    main()
