# 🫒 Olive RAG Assistant — assistant documentaire en oléiculture

Mini-projet RAG — module *Prompt Engineering & Agentic IA* (5ᵉ année Génie Informatique DS, 2026-2027).

Application de question-réponse fondée sur le **Retrieval-Augmented Generation** : elle répond aux
questions pratiques sur la culture de l'olivier (besoins en eau, irrigation, récolte, stockage,
trituration) **uniquement à partir de guides techniques de la FAO et de l'ONUDI**, en citant le
document et la page de chaque information, et signale quand le corpus ne permet pas de répondre.

---

## 1. Corpus documentaire

3 documents, 40 pages (39 après retrait d'une page de bibliographie), 1 en français et 2 en anglais.
Tous sont inclus dans `data/` ; les métadonnées (titre, URL, langue, décalage de page) sont dans
[`data/sources.json`](data/sources.json).

| Fichier | Document | Langue | Pages | Source |
|---|---|---|---|---|
| `FAO_Crop_info_Olive.pdf` | FAO, *Crop Information: Olive* (Land & Water) | EN | 4 | [fao.org](https://www.fao.org/land-water/databases-and-software/crop-information/olive/en/) — page inaccessible en décembre 2026, contenu récupéré via [web.archive.org](https://web.archive.org/) |
| `FAO_ID66_Olive_irrigation.pdf` | FAO, *Crop yield response to water* (Irrigation and Drainage Paper 66, 2012), chapitre Olive | EN | 14 (p. 300–313) | [fao.org/4/i2800e/i2800e09.pdf](https://fao.org/4/i2800e/i2800e09.pdf) |
| `ONUDI_Guide_producteur_huile_olive.pdf` | ONUDI, *Guide du producteur de l'huile d'olive* (2007) | FR | 22 (p. 4–25) | [downloads.unido.org](https://downloads.unido.org/ot/47/44/4744333/70520_GUIDE_DU_PROD._DE_LHUILE_DOLIVE.pdf) |

**Droits d'utilisation.** Extraits utilisés à des fins pédagogiques non commerciales, avec mention de
la source. Le guide de l'ONUDI autorise la citation de parties de la publication à des fins éducatives
et de recherche, à condition de créditer l'ONUDI. Les documents de la FAO restent la propriété de la FAO.

---

## 2. Architecture du pipeline

```
INGESTION (une fois)    python -m scripts.ingest
  PDF ─► 1. Loading ─► 2. Parsing & Preprocessing ─► 3. Chunking ─► 4. Embeddings ─► 5. Index Chroma (chroma_db/)

QUESTION-RÉPONSE        streamlit run app.py
  Question ─► 6. Retrieval (Top-4) ─► 7. Prompt (contexte + règles) ─► 8. LLM Groq ─► réponse + sources
```

| Étape | Fichier | Fonction(s) principale(s) | Choix technique |
|---|---|---|---|
| 1. Loading | `src/loader.py` | `load_sources()`, `load_documents()` | Manifeste `data/sources.json` + **PyMuPDF** |
| 2. Parsing & Preprocessing | `src/preprocessing.py` | `extract_pages()`, `find_repeated_headers()`, `clean_text()`, `strip_references()`, `preprocess_documents()` | Extraction page par page ; suppression des en-têtes répétés, ligatures, lettrines, bibliographie ; reconstruction des paragraphes |
| 3. Chunking & Metadata | `src/chunker.py` | `chunk_documents()` | **LangChain** `RecursiveCharacterTextSplitter` (800 caractères, chevauchement 120), un chunk ne chevauche jamais deux pages |
| 4. Embeddings | `src/embeddings.py` | `embed_texts()`, `embed_query()` | **`intfloat/multilingual-e5-small`** (384 dim., 512 tokens, multilingue FR/EN) |
| 5. Indexing & Storage | `src/vector_store.py` | `build_index()`, `load_index()` | **ChromaDB** persistant, index HNSW, distance cosinus |
| 6. Retrieval | `src/retriever.py` | `search_corpus()`, `is_relevant()` | Recherche dense Top-4 **équilibrée par langue** (2 FR + 2 EN) + seuil de similarité 0,80 |
| 7. Context Augmentation | `src/prompt_builder.py` | `build_prompt()` | Prompt système à 8 règles (contexte uniquement, citations [n], refus explicite…) |
| 8. Answer Generation | `src/generator.py`, `src/rag_pipeline.py` | `generate_answer()`, `answer_question()` | **Groq** `openai/gpt-oss-120b` (raisonnement « low », température 0,5) ; vérification des citations |
| Interface | `app.py` | — | **Streamlit** : réponse, sources, mode diagnostic, historique de session |

Tous les paramètres sont centralisés dans [`src/config.py`](src/config.py).

---

## 3. Installation

Prérequis : **Python 3.10 ou plus récent**, une clé API Groq gratuite ([console.groq.com/keys](https://console.groq.com/keys)).

```bash
git clone https://github.com/mohamedrayen-boumiza/olive-rag-assistant.git
cd olive-rag-assistant

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Configurer la clé API (jamais versionnée, `.env` est dans `.gitignore`) :

```bash
# Windows
copy .env.example .env
# Linux / macOS
cp .env.example .env
```

puis remplacer `votre_cle_groq_ici` par votre clé dans `.env`.

---

## 4. Lancement

```bash
# 1. Construire l'index vectoriel (≈ 15 à 40 s ; le modèle d'embedding, ~470 Mo,
#    est téléchargé automatiquement au premier lancement)
python -m scripts.ingest

# 2. Lancer l'interface
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501.

**Fonctionnalités :**
- saisie d'une question et affichage de la réponse avec ses **sources cliquables (document et page)** ;
- **mode diagnostic** (barre latérale) : affiche les 4 chunks récupérés, leur score et leur source ;
- **signalement de l'information insuffisante** quand le corpus ne permet pas de répondre ;
- **historique des échanges** conservé pendant la session (bouton pour l'effacer).

> Relancer `python -m scripts.ingest` après toute modification du corpus, du nettoyage,
> de la taille des chunks ou du modèle d'embedding.

---

## 5. Tests et évaluation

Chaque étape du pipeline possède un script de test (à lancer depuis la racine du projet) :

```bash
python -m tests.test_step0_setup          # configuration et clé API
python -m tests.test_step1_loader         # documents chargés
python -m tests.test_step2_preprocessing  # texte avant / après nettoyage
python -m tests.test_step3_chunker        # chunks et métadonnées
python -m tests.test_step4_embeddings     # dimension, tokens, recherche multilingue
python -m tests.test_step5_vector_store   # indexation et persistance
python -m tests.test_step6_retriever      # Top-k et sources
python -m tests.test_step7_prompt         # prompt envoyé au LLM
python -m tests.test_step8_generation     # tests T1 à T5 de bout en bout
```

`test_step8_generation` enregistre les réponses dans `tests/results_T1_T5.md`.

**Évaluation du retrieval** (`python -m scripts.calibrate_threshold`, 7 questions dont la réponse est
connue et 5 questions hors corpus) :

| Stratégie | Hit@4 | MRR |
|---|---|---|
| Recherche simple | 4/7 (57 %) | 0,464 |
| **Recherche équilibrée par langue (retenue)** | **5/7 (71 %)** | **0,512** |

Le seuil de similarité 0,80 ne rejette aucune des 7 questions du corpus et détecte 3 des 5 questions
hors corpus ; les autres sont refusées par le LLM grâce à la consigne du prompt.
`python -m scripts.diagnose_retrieval` analyse les deux échecs restants.

---

## 6. Limites et améliorations

- **Recherche interlangue** : questions en français, 2 documents sur 3 en anglais. Le modèle
  d'embedding favorise les passages écrits dans la langue de la question ; l'équilibrage par langue
  corrige en partie ce biais. *Amélioration :* traduire la question en anglais avec le LLM et fusionner
  les deux recherches (le diagnostic montre un gain de rang pour les deux questions en échec).
- **Tableaux aplatis** par l'extraction PDF : le chunk contenant le tableau des coefficients culturaux
  (Kc) est « dilué » par les valeurs numériques.
- **Contexte géographique** : le guide de l'ONUDI décrit la situation au Maroc (le prompt impose de le
  préciser) ; aucun document n'est spécifique aux variétés tunisiennes.
- **Évolution prévue** : transformer l'assistant en **agent** — `search_corpus()` devient un outil,
  complété par un outil météo (évapotranspiration ET0) et un outil de calcul des besoins en eau
  (ETc = Kc × ET0).

---

## 7. Structure du dépôt

```
olive-rag-assistant/
├── app.py                     # interface Streamlit
├── data/                      # corpus (3 PDF) + sources.json
├── src/                       # pipeline RAG (une étape = un module)
├── scripts/
│   ├── ingest.py              # étapes 1 à 5
│   ├── calibrate_threshold.py # évaluation du retrieval et calibrage du seuil
│   └── diagnose_retrieval.py  # diagnostic des échecs
├── tests/                     # un test par étape
├── requirements.txt
├── .env.example               # modèle de configuration (sans clé)
└── .gitignore                 # exclut .env et chroma_db/
```

---

**Auteur :** Mohamed Rayen BOUMIZA — École Polytechnique de Sousse
