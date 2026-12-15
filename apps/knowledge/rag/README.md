# RAG — ingestion, recherche et évaluation

Brique RAG du projet « Qualité prédictive » : on transforme le corpus documentaire en passages, avec leur document et leur page, dans une base SQLite. Chaque passage est indexé deux fois : en plein texte (FTS5, classement BM25) et par un embedding (sqlite-vec). La recherche retenue est la recherche vectorielle (voir « Résultats »). On mesure ensuite si la bonne page est retrouvée pour les questions du jeu de test.

## Organisation

```
knowledge/
├── docs/
│   ├── INVENTAIRE.md          <- liste des documents, sources, licences
│   └── private/               <- PDF du corpus, NON versionnés (.gitignore)
└── rag/
    ├── ingest.py              <- conversion Docling -> passages -> SQLite FTS5
    ├── embed.py               <- embeddings des passages -> table sqlite-vec
    ├── retrieval.py           <- recherche BM25, vectorielle et hybride (RRF)
    ├── eval_retrieval.py      <- Recall@3 / Recall@5 / MRR des 3 modes sur un jeu de test
    ├── search.py              <- recherche interactive (débogage)
    ├── requirements.txt
    └── eval/
        ├── questions_test_v0.csv / .md   <- jeu de 10 questions test (corpus anglais)
        ├── questions_test_fr_v0.csv      <- 21 questions sur le manuel WEG en français
        └── baseline_*.txt                <- résultats de référence
```

Les PDF, la base `rag.sqlite` et le dossier `cache/` ne sont pas versionnés : plusieurs documents fabricants sont sous droit d'auteur et le dépôt est public. Télécharger les documents depuis les liens de `docs/INVENTAIRE.md` dans `knowledge/docs/private/`.

## Installation

```bash
cd knowledge/rag
python -m venv .venv
# Windows : .venv\Scripts\activate    Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
```

Tous les scripts s'exécutent dans cet environnement (sqlite-vec et sentence-transformers y sont installés).

Au premier lancement, Docling et le modèle d'embeddings sont téléchargés depuis Hugging Face (quelques centaines de Mo). Ensuite, tout fonctionne hors ligne.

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

Durée : de 3 à 13 s par page sur CPU selon le document (13 s pour le manuel WEG en français, dont certaines pages sont chargées en dessins vectoriels). Les passages suivants prennent quelques secondes grâce au cache.

**`ingest.py` recrée la base : relancer `embed.py` ensuite.**

## 2. Embeddings

```bash
python embed.py                  # modèle par défaut : multilingual-e5-small
python embed.py --model bge-m3   # autre modèle, dans sa propre table : on peut comparer
```

- Modèles prévus (`MODELS` dans `retrieval.py`) : `e5-small` (`intfloat/multilingual-e5-small`), `e5-base`, `bge-m3` (`BAAI/bge-m3`). Tous gèrent le français et tournent sur CPU.
- Vecteurs normalisés, stockés dans une table `passages_vec_<modèle>` (sqlite-vec, distance cosinus), dans la même base que les passages.
- Les modèles E5 lisent au plus 512 tokens : la fin des passages les plus longs n'est pas vue. Le script affiche combien de passages sont tronqués.

## 3. Évaluation

```bash
python eval_retrieval.py --questions eval/questions_test_fr_v0.csv               # BM25, vectoriel et hybride
python eval_retrieval.py --questions eval/questions_test_v0.csv --lang en        # version anglaise
python eval_retrieval.py --mode bm25 ...      # un seul mode ; --model bge-m3 ; -v : top 5 de chaque question
```

- **BM25** : la question est réduite à ses mots-clés (sans mots vides ni accents), reliés par `OR`. FTS5 les classe ensuite avec BM25.
- **Vectoriel** : similarité cosinus entre l'embedding de la question et celui de chaque passage.
- **Hybride** : Reciprocal Rank Fusion des 50 premiers résultats de chaque mode (score = somme de 1/(60 + rang)). On fusionne des rangs, car les scores BM25 et cosinus ne sont pas comparables.
- **cos1** : similarité du meilleur passage en vectoriel (ne permet pas de décider de s'abstenir, voir « Résultats »).
- **Recall@3 / Recall@5** : part des questions pour lesquelles au moins une page attendue (colonne `sources_attendues`, au format `doc:page_pdf|doc:page_pdf`) figure dans les 3 ou 5 premiers passages.
- **MRR@10** : moyenne de 1/rang de la première bonne page.
- Les questions sans source attendue (abstention) sont affichées mais exclues du calcul.

## 4. Recherche interactive

```bash
python search.py "Quelle limite de vibration à vide ?"   # recherche vectorielle par défaut
python search.py --mode bm25 -k 10                        # mode interactif, top 10
```

Affiche la requête FTS5 générée, puis les meilleurs passages (document, page, score) avec les mots de la question entre [crochets]. En vectoriel, un passage peut remonter sans aucun mot commun avec la question. La recherche est la même que dans `eval_retrieval.py`, ce qui permet de comprendre pourquoi une question réussit ou échoue.

## Résultats

**Recherche retenue : vectorielle, `multilingual-e5-small`, en donnant les 5 premiers passages au LLM** (mode par défaut de `search.py`).

Manuel WEG en français, `eval/questions_test_fr_v0.csv`, 17 questions avec réponse et 4 sans réponse (15/12/2026) :

|          | BM25 | Vectoriel | Hybride (RRF) |
|----------|------|-----------|---------------|
| Recall@3 | 82 % | 76 %      | 82 %          |
| Recall@5 | 88 % | **94 %**  | 88 %          |
| MRR@10   | 0,67 | 0,75      | 0,76          |

- Le vectoriel est le seul mode qui met la bonne page dans le top 7 pour **toutes** les questions ; BM25 et l'hybride en ratent deux (Q02, Q07), qui sont formulées avec d'autres mots que le manuel (« température du palier » contre « surchauffe des roulements »).
- Avec le top 5, le vectoriel trouve 16 questions sur 17. Le top 3 ne suffit pas.
- Les 11 questions ajoutées (Q11-Q21) reprennent souvent le vocabulaire du manuel, ce qui favorise BM25 ; les 6 premières, écrites à partir de scénarios d'alerte, le favorisent beaucoup moins (vectoriel 83 % contre BM25 50 % en Recall@3).
- Les tableaux faits surtout de chiffres sont laissés hors de l'index vectoriel (voir `embed.py`) : ils remontaient en tête pour presque toutes les questions.

Essayé sans succès :
- **Passages de 250 ou 350 mots** (pour éviter la troncature à 512 tokens) : moins bons, car les tableaux et le tableau de dépannage sont coupés en morceaux. On garde 500 mots.
- **Reranker** (`BAAI/bge-reranker-v2-m3` sur les 20 premiers résultats) : Recall@3 82 %, MRR 0,71, donc pas mieux que l'hybride, pour 33 s par question sur CPU. Le petit `mmarco-mMiniLMv2` fait pire (71 %).

Abstention : **aucun score de la recherche ne permet de décider de s'abstenir.** Les 4 questions sans réponse (Q10, Q22-Q24) ont une similarité cosinus de 0,79 à 0,84, comme les vraies réponses (0,81 à 0,89). Le score du reranker ne les sépare pas non plus (Q23 : 0,22 ; Q07, qui a une réponse : 0,05). L'abstention se décidera donc au niveau du LLM : il reçoit les 5 passages et répond « preuves insuffisantes » s'ils ne contiennent pas la réponse.

Détail dans `eval/baseline_hybride_e5small_corpus_fr.txt`. Résultats BM25 plus anciens sur le corpus anglais : `eval/baseline_bm25_fr.txt` et `_en.txt` (le jeu `questions_test_v0.csv` n'est plus fiable depuis l'ajout du manuel français, qui double le manuel anglais).

## Langue du corpus

**Le corpus final sera entièrement en français.** Les 9 documents actuels, en anglais, forment un corpus de développement provisoire. Les scores ci-dessus mesurent donc surtout l'écart français → anglais, qui disparaîtra avec le corpus final. Les choix techniques visent le français :

- **BM25** : FTS5 n'a pas de racinisation française (« équilibrage » ne trouve pas « équilibrer »). Il faudra raciniser le texte et la requête en Python (ex. Snowball français) avant l'indexation.
- **Embeddings** : modèle qui gère bien le français, utilisable sur CPU (ex. `BAAI/bge-m3`, `intfloat/multilingual-e5-base`). Un modèle multilingue reste utile si des documents anglais demeurent.
- **Évaluation** : refaire le jeu de test sur les documents français dès qu'ils arrivent. Premier pas : `eval/questions_test_fr_v0.csv` reprend 7 questions du jeu v0 (Q01-Q03, Q05-Q07, Q10, mêmes identifiants) et en ajoute 14 (Q11-Q24, dont 3 sans réponse), avec des sources attendues dans la traduction française du manuel WEG (n°10 de l'inventaire, édition 2021).

```bash
python eval_retrieval.py --questions eval/questions_test_fr_v0.csv
```

## Prochaines étapes

1. Refaire le jeu de test sur les documents français définitifs dès qu'ils arrivent, et vérifier que les résultats tiennent.
2. Abstention : la confier au LLM (consigne : répondre « preuves insuffisantes » si les 5 passages ne contiennent pas la réponse) et la tester sur Q10 et Q22-Q24.
3. Brancher les règles versionnées (R-xx) et la base d'incidents.
