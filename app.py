"""Interface Streamlit de l'assistant documentaire Olive RAG.

Lancer :  streamlit run app.py
(L'index doit exister : python -m scripts.ingest)

L'interface ne contient aucune logique métier : elle appelle answer_question()
(src/rag_pipeline.py) et affiche le résultat.
"""
import json

import streamlit as st

from src.config import LLM_MODEL, MIN_SIMILARITY, SOURCES_FILE, TOP_K
from src.embeddings import get_embedding_model
from src.rag_pipeline import answer_question
from src.retriever import get_collection

st.set_page_config(page_title="Assistant Olivier — RAG", page_icon="🫒", layout="wide")


# ---------------------------------------------------------------------------
# Chargement unique des ressources lourdes (modèle d'embedding + index Chroma)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Chargement du modèle et de l'index...")
def load_resources() -> int:
    get_embedding_model()
    return get_collection().count()


@st.cache_data
def load_sources() -> list[dict]:
    return json.loads(SOURCES_FILE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Affichage d'un échange
# ---------------------------------------------------------------------------
def show_result(result: dict, diagnostic: bool) -> None:
    with st.chat_message("assistant", avatar="🫒"):
        if result.get("error"):
            st.error(result["error"])
            return

        if result["refused"]:
            st.warning(result["answer"])
            st.caption(f"Information insuffisante dans le corpus — {result['reason']}.")
        else:
            st.markdown(result["answer"])

        if result["sources"]:
            st.markdown("**Sources citées :**")
            for s in result["sources"]:
                st.markdown(f"- **[{s['num']}]** [{s['label']}]({s['url']})")

        st.caption(f"Réponse générée en {result['duration_s']} s")

        if diagnostic and result["hits"]:
            with st.expander(f"Mode diagnostic — {len(result['hits'])} chunks récupérés"):
                for h in result["hits"]:
                    m = h["metadata"]
                    st.markdown(
                        f"**[{h['rank']}] score {h['score']:.3f}** — {m['publisher']}, "
                        f"*{m['title']}*, p. {m['page']} (`{h['id']}`, langue : {m['lang']})"
                    )
                    st.text(h["text"])
                    st.divider()


# ---------------------------------------------------------------------------
# Barre latérale
# ---------------------------------------------------------------------------
n_vectors = load_resources()

with st.sidebar:
    st.header("🫒 Assistant Olivier")
    st.write("Réponses sur la culture de l'olivier, l'irrigation, la récolte et "
             "la production d'huile, à partir de guides de la FAO et de l'ONUDI.")

    diagnostic = st.toggle("Mode diagnostic (afficher les chunks)", value=False)

    if st.button("🗑️ Effacer l'historique", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.subheader("Corpus")
    for s in load_sources():
        st.markdown(f"- [{s['publisher']} — {s['title']}]({s['url']}) ({s['lang'].upper()})")

    st.subheader("Paramètres")
    st.caption(f"LLM : {LLM_MODEL} (Groq)  \n"
               f"Top-k : {TOP_K} (2 FR + 2 EN)  \n"
               f"Seuil de similarité : {MIN_SIMILARITY}  \n"
               f"Vecteurs indexés : {n_vectors}")


# ---------------------------------------------------------------------------
# Zone principale : historique de la session + nouvelle question
# ---------------------------------------------------------------------------
st.title("Assistant documentaire — Oléiculture")
st.caption("Posez votre question en français. Chaque réponse cite ses sources (document et page).")

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(item["question"])
    show_result(item, diagnostic)

question = st.chat_input("Ex. : Pourquoi le gaulage est-il déconseillé pour récolter les olives ?")
if question:
    with st.chat_message("user"):
        st.markdown(question)
    with st.spinner("Recherche dans les documents et génération de la réponse..."):
        try:
            result = answer_question(question)
        except RuntimeError as exc:          # clé absente, quota Groq, réseau...
            result = {"question": question, "error": str(exc)}
    st.session_state.history.append(result)
    show_result(result, diagnostic)
