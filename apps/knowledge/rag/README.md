# RAG — ingestion, recherche et évaluation

Brique RAG du projet « Qualité prédictive » : on transforme le corpus documentaire en passages, avec leur document et leur page, dans une base SQLite. Chaque passage est indexé deux fois : en plein texte (FTS5, classement BM25) et par un embedding (sqlite-vec). La recherche retenue est la recherche vectorielle avec le modèle `bge-m3` (voir « Résultats »). On mesure ensuite si la bonne page est retrouvée pour les questions du jeu de test.

## Organisation

```
apps/knowledge/
├── docs/
│   ├── INVENTAIRE.md          <- liste des documents, sources, licences
│   ├── internes/              <- sources des documents internes (n° 20+), générés en PDF dans private/
│   └── private/               <- PDF du corpus, NON versionnés (.gitignore)
└── rag/
    ├── ingest.py              <- conversion Docling -> passages -> SQLite FTS5 (--multimodal : OCR + figures)
    ├── describe_figures.py    <- description des figures par un VLM local (Qwen3-VL), mise en cache
    ├── embed.py               <- embeddings des passages -> table sqlite-vec
    ├── retrieval.py           <- recherche BM25, vectorielle et hybride (RRF)
    ├── eval_retrieval.py      <- Recall@3 / Recall@5 / MRR des 3 modes sur un jeu de test
    ├── search.py              <- recherche interactive (débogage)
    ├── requirements.txt
    └── eval/
        ├── questions_test_fr_v0.csv      <- 21 questions sur le corpus français (jeu de test actuel)
        ├── questions_test_v0.csv / .md   <- ancien jeu de 10 questions (corpus anglais, historique)
        └── baseline_*.txt                <- résultats de référence
```

Les PDF, la base `rag.sqlite` et le dossier `cache/` ne sont pas versionnés : plusieurs documents fabricants sont sous droit d'auteur et le dépôt est public. Télécharger les documents publics depuis les liens de `docs/INVENTAIRE.md` dans `apps/knowledge/docs/private/`, puis générer les documents internes avec `docs/internes/build_pdf.py` (voir `docs/internes/MAINTENANCE.md`).

## Installation

```bash
cd apps/knowledge/rag
python -m venv .venv
# Windows : .venv\Scripts\activate    Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
```

Tous les scripts s'exécutent dans cet environnement (sqlite-vec et sentence-transformers y sont installés).

Au premier lancement, Docling et le modèle d'embeddings sont téléchargés depuis Hugging Face (environ 3 Go, dont 2,2 Go pour `bge-m3`). Ensuite, tout fonctionne hors ligne.

## 1. Ingestion

```bash
python ingest.py --corpus ../docs/private --db rag.sqlite
```

- Docling convertit chaque PDF. L'OCR est désactivé, car tous les PDF du corpus ont une couche texte. L'extraction des tableaux est activée, et chaque tableau est stocké en Markdown.
- Les en-têtes et pieds de page sont retirés, car ils sont répétés à chaque page et brouillent BM25.
- Une page donne un ou plusieurs passages d'au plus 500 mots, avec 50 mots de recouvrement quand une page est coupée. **Un passage ne déborde jamais sur la page suivante**, pour que la citation (document + page) soit exacte.
- Chaque passage commence par le dernier titre de section vu, entre crochets.
- `page` est le numéro de page **dans le fichier PDF** (1 = première page), et non le numéro imprimé.
- Les `.md` dont le nom commence par deux chiffres sont aussi lus, sans Docling : une section `##` y joue le rôle d'une page, et son titre est stocké dans la colonne `section` pour la citation.
- La conversion est mise en cache dans `cache/`. Relancer le script après une modification du découpage ne reconvertit pas les PDF. Supprimer `cache/` pour forcer une nouvelle conversion.

Durée : de 3 à 70 s par page sur CPU selon le document (70 s pour le guide ABB et 13 s pour le manuel WEG, dont certaines pages sont chargées en dessins vectoriels). Les passages suivants prennent quelques secondes grâce au cache.

**`ingest.py` recrée la base : relancer `embed.py` ensuite.**

### 1 bis. Mode multimodal (OCR et figures)

Inspiré de RAG-Anything (voir la bibliographie) : chaque page est séparée en texte, tableaux et figures, et chaque figure devient un passage à part, décrit par un modèle vision-langage local.

```bash
python describe_figures.py                                   # convertit les PDF et décrit les figures (Qwen3-VL-4B par défaut)
python ingest.py --multimodal                                # recrée la base avec les passages « figure »
python embed.py
python eval_retrieval.py --questions eval/questions_test_v2.csv
```

- **OCR** : EasyOCR (français et anglais), seulement sur les zones sans couche texte. C'est ce qui rend lisible le rapport scanné n° 28 (0 passage sans OCR). RapidOCR, choisi par défaut par Docling, télécharge ses modèles sur un site bloqué par certains réseaux.
- **Figures** : Docling enregistre chaque figure en PNG (`cache/images/`), avec sa page, sa légende et le titre de section en vigueur. Les images de moins de 120 px (logos) sont ignorées. Docling coupe en deux les graphiques à deux panneaux (« avant / après ») : `ingest.py` recolle les deux moitiés, sinon chaque moitié est décrite sans l'autre.
- **Description** : `describe_figures.py` demande au VLM le type de figure, les axes et unités, les valeurs lisibles (pics, instants des changements, valeurs avant et après, points hors limites) et une phrase de synthèse. Le VLM lit la figure, il ne diagnostique rien. Les descriptions sont mises en cache dans `cache/figures/<doc>.json`, par image et par modèle. Une figure identique dans deux documents (révisions A et B) n'est décrite qu'une fois.
- **Index** : un passage par figure (`kind = 'figure'`, `asset` = chemin de l'image), rattaché à sa page : « [Figure — section] légende + Description de la figure : … ». La citation reste « document + page », et l'interface peut afficher l'image.
- **Modèle** : `Qwen/Qwen3-VL-4B-Instruct` (environ 9 Go en bf16). Le 2B a été écarté parce qu'il invente des pics sur les graduations de l'axe. Sur CPU, compter 1 min par figure, soit environ 45 min pour les docs internes. **C'est un calcul unique** : la recherche n'utilise que le cache. Avec un GPU, on peut passer par un serveur vLLM local (`--backend openai --url http://localhost:8000/v1`).
- Les 59 figures du manuel WEG (schémas de montage) n'ont pas été décrites sur CPU : `--only 20_ 21_ …` limite le calcul aux documents internes. Sans description, une figure est indexée par sa légende seule.

## 2. Embeddings

```bash
python embed.py                    # modèle par défaut : bge-m3 (environ 10 min pour 200 passages sur CPU)
python embed.py --model e5-small   # modèle plus léger, dans sa propre table : on peut comparer
```

- Modèles prévus (`MODELS` dans `retrieval.py`) : `bge-m3` (`BAAI/bge-m3`, par défaut), `e5-small` (`intfloat/multilingual-e5-small`), `e5-base`. Tous gèrent le français et tournent sur CPU.
- Vecteurs normalisés, stockés dans une table `passages_vec_<modèle>` (sqlite-vec, distance cosinus), dans la même base que les passages.
- `bge-m3` lit 1 024 tokens par passage, contre 512 pour les modèles E5 : avec E5, la fin d'un passage sur deux n'est pas vue. Le script affiche combien de passages sont tronqués.
- Les tableaux faits surtout de chiffres et les pages presque vides (couverture, contacts) restent hors de l'index vectoriel : leurs vecteurs ressemblent à tout et passaient devant les bonnes réponses.

## 3. Évaluation

```bash
python eval_retrieval.py --questions eval/questions_test_fr_v0.csv               # BM25, vectoriel et hybride
python eval_retrieval.py --questions eval/questions_test_v0.csv --lang en        # version anglaise
python eval_retrieval.py --mode bm25 ...      # un seul mode ; --model e5-small ; -v : top 5 de chaque question
```

- **BM25** : la question est réduite à ses mots-clés (sans mots vides ni accents), reliés par `OR`. FTS5 les classe ensuite avec BM25.
- **Vectoriel** : similarité cosinus entre l'embedding de la question et celui de chaque passage.
- **Hybride** : Reciprocal Rank Fusion des 50 premiers résultats de chaque mode (score = somme de 1/(60 + rang)). On fusionne des rangs, car les scores BM25 et cosinus ne sont pas comparables.
- **cos1** : similarité du meilleur passage en vectoriel (premier indice pour s'abstenir, voir « Résultats »).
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

**Recherche retenue : vectorielle, modèle `bge-m3`, en donnant les 5 premiers passages au LLM** (réglages par défaut de `search.py`).

Corpus français (documents n°10 à 13 de l'inventaire : WEG, Leroy-Somer, ABB, Eduscol), `eval/questions_test_fr_v0.csv`, 17 questions avec réponse et 4 sans réponse (16/12/2026) :

|          | BM25 | Vectoriel `bge-m3` | Hybride (RRF) | Vectoriel `e5-small` |
|----------|------|--------------------|---------------|----------------------|
| Recall@3 | 71 % | 76 %               | **82 %**      | 71 %                 |
| Recall@5 | 82 % | **94 %**           | 88 %          | 71 %                 |
| MRR@10   | 0,58 | **0,76**           | 0,69          | 0,57                 |

- Avec 5 passages, le vectoriel `bge-m3` trouve 16 questions sur 17 ; seule Q03 (surcharge) sort au-delà du top 10.
- `bge-m3` fait bien mieux que `e5-small` parce qu'il lit des passages deux fois plus longs : avec `e5-small`, 96 passages sur 205 étaient tronqués, contre 4.
- L'hybride a le meilleur Recall@3, mais BM25 lui fait perdre Q02 (« température du palier » contre « surchauffe des roulements ») : on garde le vectoriel seul.
- Une question peut avoir sa réponse dans plusieurs documents : la colonne `sources_attendues` liste toutes les pages qui répondent (par exemple les limites de vibration sont chez WEG p. 42 et ABB p. 66).

Essayé sans succès (sur le manuel WEG seul, avec `e5-small`) :
- **Passages de 250 ou 350 mots** : moins bons, car les tableaux et le tableau de dépannage sont coupés en morceaux. On garde 500 mots.
- **Reranker** (`BAAI/bge-reranker-v2-m3` sur les 20 premiers résultats) : pas mieux que l'hybride, pour 33 s par question sur CPU. Le petit `mmarco-mMiniLMv2` fait pire.

Abstention : avec `bge-m3`, la similarité du meilleur passage donne un premier indice. Les questions sans réponse obtiennent 0,45 à 0,59, les vraies réponses 0,59 à 0,72 : un seuil vers 0,56 écarterait 3 questions sans réponse sur 4 sans bloquer de vraie réponse. Cela ne suffit pas (Q10 passe) : le LLM reste chargé de répondre « preuves insuffisantes » si les 5 passages ne contiennent pas la réponse.

Détail dans `eval/baseline_bge-m3_corpus_fr.txt`. Résultats BM25 plus anciens sur le corpus anglais : `eval/baseline_bm25_fr.txt` et `_en.txt`.

### Mode multimodal, jeu de test v2 (18/12/2026)

Corpus : documents internes n° 20 à 28 + manuel WEG français (n° 10) ; les n° 11 à 13 n'étaient pas disponibles pour cette mesure. `eval/questions_test_v2.csv`, 30 questions avec réponse, dont 9 dont la réponse n'est lisible que dans une figure. Hybride (RRF), 5 passages de texte + 2 figures :

|                         | Avant (sans OCR ni figures) | Mode multimodal |
|-------------------------|-----------------------------|-----------------|
| Recall@3 (texte)        | 80 %                        | 73 %            |
| Recall@5 (texte)        | 93 %                        | 90 %            |
| MRR@10                  | 0,66                        | 0,68            |
| Fig@2 (9 q. « figure ») | 0 % (aucune figure indexée) | **89 %**        |
| Rapport scanné n° 28    | 0 passage                   | 2 pages lues    |

- Recall et Fig@2 : voir § 3. Toutes les questions « figure » trouvaient déjà la bonne page, grâce au texte de la fiche d'incident ; mais sans la figure, le LLM n'a pas la réponse (fréquence du pic, heure de la chute de courant...). Fig@2 mesure si la figure elle-même est donnée au LLM.
- **Deux canaux** (`retrieval.search_multimodal`) : mélangées au texte, les descriptions de figures évinçaient de bons passages de texte (Recall@5 tombait à 83 %). Le texte et les figures sont donc classés à part.
- Seule perte de texte : Q03 passe du rang 3 au rang 7 ; le rapport n° 28, désormais lu, parle lui aussi des masses d'essai.
- **Exactitude des descriptions** (Qwen3-VL-4B sur CPU), vérifiée à la main sur les 9 questions « figure » : 5 justes (Q20, Q24 à Q27), 2 approximatives (Q21 : 45 Hz cité mais pas comme raie dominante ; Q23 : 07:40 au lieu de 07:46), 2 fausses (Q19 : pic lu à 0,5 Hz au lieu de 3,4 Hz ; Q22 : températures négatives sur la courbe à deux axes). Le VLM lit bien les diagrammes à barres, le camembert et la carte de contrôle, et mal les valeurs fines (pic basse fréquence, second axe Y).
- Pistes : relire la figure au moment de la question, avec la question dans la consigne (boucle agentique, étape suivante) ; un VLM plus gros (Qwen2.5-VL-7B en 4 bits) sur GPU.

Détail : `eval/baseline_v2_avant_multimodal.txt` et `eval/resultats_v2_multimodal.txt`.

## Corpus

**Le RAG n'indexe que des documents en français.** Les documents de StorkMind n'arriveront pas : le corpus est constitué de documents publics en français (n°10 à 13 de `docs/INVENTAIRE.md`), à compléter par des documents internes fictifs signalés comme tels. Les documents anglais du début restent dans `docs/private/_anglais/`, que `ingest.py` ne lit pas.

BM25 n'a pas de racinisation française (FTS5 : « équilibrage » ne trouve pas « équilibrer ») ; ce n'est pas bloquant, puisque la recherche retenue est vectorielle.

## Prochaines étapes

1. Réécrire les documents internes (n° 20+, `docs/internes/`), puis ajouter des questions test écrites par une autre personne de l'équipe.
2. Abstention : la confier au LLM (consigne : répondre « preuves insuffisantes » si les 5 passages ne contiennent pas la réponse) et la tester sur Q10 et Q22-Q24.
3. Brancher les règles versionnées (`rules/regles_diagnostic.yaml`, R-xx) et le registre d'incidents (`incidents/registre_incidents.csv`).
