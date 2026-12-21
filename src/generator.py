"""Étape 8 — Answer Generation : appel du LLM (Groq, openai/gpt-oss-120b).

Ce module ne fait qu'une chose : envoyer des messages au LLM et renvoyer le texte
généré. La construction du prompt (étape 7) et l'orchestration (rag_pipeline.py)
sont ailleurs, ce qui permet de changer de modèle ou de fournisseur sans toucher au reste.
"""
from functools import lru_cache

from groq import APIConnectionError, APIStatusError, Groq, NotFoundError, RateLimitError

from src.config import (GROQ_API_KEY, LLM_MAX_TOKENS, LLM_MODEL,
                        LLM_REASONING_EFFORT, LLM_TEMPERATURE)


@lru_cache(maxsize=1)
def get_client() -> Groq:
    """Crée le client Groq une seule fois ; échoue clairement si la clé manque."""
    if not GROQ_API_KEY or GROQ_API_KEY == "votre_cle_groq_ici":
        raise RuntimeError("GROQ_API_KEY absente : renseignez-la dans le fichier .env")
    return Groq(api_key=GROQ_API_KEY)


def generate_answer(messages: list[dict],
                    model: str = LLM_MODEL,
                    temperature: float = LLM_TEMPERATURE,
                    max_tokens: int = LLM_MAX_TOKENS) -> str:
    """Envoie les messages au LLM et renvoie le texte de la réponse."""
    try:
        response = get_client().chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_tokens,
            reasoning_effort=LLM_REASONING_EFFORT,
            include_reasoning=False,          # on ne récupère que la réponse finale
        )
    except NotFoundError as exc:
        raise RuntimeError(
            f"Modèle « {model} » introuvable chez Groq (retiré ou non autorisé) : "
            "modifiez LLM_MODEL dans src/config.py (voir console.groq.com/docs/models)."
        ) from exc
    except RateLimitError as exc:
        raise RuntimeError("Limite de requêtes Groq atteinte : réessayez dans une minute.") from exc
    except APIConnectionError as exc:
        raise RuntimeError("Connexion à Groq impossible : vérifiez votre accès Internet.") from exc
    except APIStatusError as exc:
        raise RuntimeError(f"Erreur de l'API Groq ({exc.status_code}) : {exc.message}") from exc

    choice = response.choices[0]
    answer = (choice.message.content or "").strip()
    if not answer:
        # Un modèle de raisonnement peut épuiser son budget de tokens avant de répondre
        raise RuntimeError(
            f"Réponse vide du LLM (finish_reason={choice.finish_reason}) : "
            "augmentez LLM_MAX_TOKENS dans src/config.py."
        )
    return answer
