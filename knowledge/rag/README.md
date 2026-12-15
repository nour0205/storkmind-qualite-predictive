# RAG — ingestion et évaluation BM25

Première brique du RAG du projet « Qualité prédictive » : on transforme le corpus documentaire en passages, avec leur document et leur page, dans une base SQLite indexée en plein texte (FTS5). On mesure ensuite si la recherche BM25 retrouve la bonne page pour les questions du jeu de test.

## Organisation

```
knowledge/
├── docs/
│   ├── INVENTAIRE.md          <- liste des documents, sources, licences
│   └── private/               <- PDF du corpus, NON versionnés (.gitignore)
└── rag/
    ├── ingest.py              <- conversion Docling -> passages -> SQLite FTS5
    ├── eval_bm25.py           <- Recall@3 / Recall@5 / MRR sur le jeu de test
    ├── requirements.txt
    └── eval/
        ├── questions_test_v0.csv / .md   <- jeu de 10 questions test
        └── baseline_bm25_fr.txt / _en.txt <- premiers résultats
```

Les PDF, la base `rag.sqlite` et le dossier `cache/` ne sont pas versionnés : plusieurs documents fabricants sont sous droit d'auteur et le dépôt est public. Télécharger les documents depuis les liens de `docs/INVENTAIRE.md` dans `knowledge/docs/private/`.

## Installation

```bash
cd knowledge/rag
python -m venv .venv
# Windows : .venv\Scripts\activate    Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
```

Au premier lancement, Docling télécharge ses modèles de mise en page et de tableaux depuis Hugging Face (quelques centaines de Mo). Ensuite, tout fonctionne hors ligne.

## 1. Ingestion

```bash
python ingest.py --corpus ../docs/private --db rag.sqlite
```

- Docling convertit chaque PDF. L'OCR est désactivé, car tous les PDF du corpus ont une couche texte. L'extraction des tableaux est activée, et chaque tableau est stocké en Markdown.
- Les en-têtes et pieds de page sont retirés, car ils sont répétés à chaque page et brouillent BM25.
- Une page donne un ou plusieurs passages d'au plus 500 mots, avec 50 mots de recouvrement quand une page est coupée. **Un passage ne déborde jamais sur la page suivante**, pour que la citation (document + page) soit exacte.
- Chaque passage commence par le dernier titre de section vu, entre crochets.
- `page` est le numéro de page **dans le fichier PDF** (1 = première page), et non le numéro imprimé.
- La conversion est mise en cache dans `cache/`. Relancer le script après une modification du découpage ne reconvertit pas les PDF. Supprimer `cache/` pour forcer une nouvelle conversion.

Durée : environ 3 s par page sur un CPU à 4 cœurs, soit une quarantaine de minutes pour tout le corpus au premier passage. Les passages suivants prennent quelques secondes grâce au cache.

## 2. Évaluation BM25

```bash
python eval_bm25.py --db rag.sqlite --questions eval/questions_test_v0.csv          # questions en français
python eval_bm25.py --db rag.sqlite --questions eval/questions_test_v0.csv --lang en  # version anglaise
python eval_bm25.py ... -v    # affiche les 5 premiers passages de chaque question
```

- La question est réduite à ses mots-clés (sans mots vides ni accents), reliés par `OR`. FTS5 les classe ensuite avec BM25.
- **Recall@3 / Recall@5** : part des questions pour lesquelles au moins une page attendue (colonne `sources_attendues`, au format `doc:page_pdf|doc:page_pdf`) figure dans les 3 ou 5 premiers passages.
- **MRR@10** : moyenne de 1/rang de la première bonne page.
- Les questions sans source attendue (abstention) sont affichées mais exclues du calcul.

## Résultat de référence (11/12/2026)

BM25 seul : Recall@3 = 3/9 (33 %), en français comme en anglais. Les questions sur les seuils et le capteur passent, celles sur les explications d'alerte, les procédures et le courant échouent. Détail dans `eval/baseline_bm25_fr.txt`.

## Prochaines étapes

1. Embeddings multilingues (ex. `BAAI/bge-m3` ou `intfloat/multilingual-e5-base`) pour la recherche sémantique, puis fusion avec BM25 (Reciprocal Rank Fusion).
2. Comparer BM25, embeddings et hybride sur le même jeu de test.
3. Brancher les règles versionnées (R-xx) et la base d'incidents.
