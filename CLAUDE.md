# CLAUDE.md — StorkMind qualité prédictive

Contexte pour Claude Code (et pour tout nouvel arrivant). Garder ce fichier **court et vrai** : s'il contredit le code, c'est le fichier qu'on corrige. Les détails vont dans les `README.md` des briques et dans `docs/decisions/`.

## Objectif

Démonstrateur étudiant CESI × StorkMind (AlsaceTech). Un prototype Arduino (ICAM) enregistre le **courant moteur**, la **température (PT100)** et la **vibration 3 axes** d'un banc moteur. On veut :

1. détecter une anomalie (**balourd**) avec un modèle **non supervisé** appris sur le normal (à vide, en charge) ;
2. relier cette dérive à un défaut qualité via une **base qualité fictive** et des règles signaux → causes ;
3. **expliquer** la cause probable avec un petit LLM local + RAG, en citant la règle et les preuves chiffrées.

Critères de réussite (soutenance du 22/01/2027) : balourd détecté sans fausse alerte en charge, chaque alerte expliquée et sourcée, 100 % local, une personne extérieure relance la démo seule.

## Règles non négociables

- **Le LLM explique, il ne détecte jamais.** La décision d'alerte vient uniquement de `detection/`. Ne jamais proposer de faire classer ou scorer les signaux par le LLM.
- **100 % local et hors ligne** à l'exécution : pas d'API cloud (OpenAI, Anthropic, etc.), pas de téléchargement au lancement de la démo.
- **Dépôt public** : ne jamais créer, lire pour les recopier, ni committer de données brutes ICAM/StorkMind, de documents confidentiels, de `.env`, de clés, de poids de modèle ou d'index RAG. Respecter `.gitignore`. Seuls de petits extraits anonymisés et validés vont dans `data/samples/`.
- **Contrainte matérielle** : le LLM tourne sur un GPU d'environ **8 Go de VRAM** (modèle 4-8B quantifié 4 bits). Extraction de documents et embeddings sur CPU.
- Hors périmètre (sauf accord StorkMind) : vraie ligne de production, nouveaux capteurs, cloud.

## Architecture

Pipeline séquentiel, une brique = un dossier = un binôme :

```
data/ (A)  →  detection/ (A)  →  knowledge/ (B)  →  llm/ (C)
                                      ↑
                    backend/ (C, FastAPI) orchestre  ⇄  frontend/ (C, React)
```

| Dossier | Rôle | Entrée → sortie attendue |
|---|---|---|
| `data/` | Lecture CSV carte SD (et flux série), contrôle qualité, synchro des 3 capteurs | fichiers bruts → série temporelle synchronisée |
| `detection/` | Fenêtres glissantes, indicateurs (RMS, écart-type, crête, kurtosis…), modèle non supervisé (Isolation Forest / OC-SVM / autoencodeur), seuil | série → score par fenêtre + alerte + indicateurs en cause |
| `knowledge/` | Base qualité fictive (lots, pièces, Ra), règles signaux → causes → vérifications, incidents SQLite, indexation RAG (Docling + recherche hybride) | alerte → règles et passages pertinents |
| `llm/` | Service LLM local (vLLM), prompts, génération | alerte + contexte → explication citant la règle |
| `backend/` | API FastAPI qui enchaîne les briques, mode rejeu, export PDF/CSV | — |
| `frontend/` | Un seul écran : courbes, état, alerte, cause, export | — |
| `scripts/` | Lancement en une commande | — |
| `tests/` | Tests d'intégration, `fixtures/` | — |
| `docs/` | Biblio, comptes rendus, schémas, **décisions (`docs/decisions/`)** | — |

Les formats exacts échangés entre briques ne sont **pas encore figés** : avant d'en coder un, vérifier `docs/decisions/` et, à défaut, proposer un ADR plutôt que d'inventer un format en silence.

## Stack

- Python **3.11+** pour toutes les briques sauf le frontend.
- Backend : FastAPI. Frontend : React (outil de build non choisi).
- LLM : vLLM, modèle 4-8B en 4 bits (modèle précis non choisi). Configuration via `.env` (voir `.env.example` : `LLM_MODEL`, `LLM_PORT`, `API_PORT`, `DATA_DIR`).
- RAG : Docling (extraction), recherche hybride (lexicale + vectorielle), incidents en SQLite.
- Détection : scikit-learn probable (Isolation Forest, One-Class SVM) ; autoencodeur en option.

## Commandes

> Aucun code n'existe encore : les commandes ci-dessous sont des **cibles**. Les mettre à jour dès qu'elles fonctionnent réellement.

```bash
cp .env.example .env            # puis adapter
./scripts/start.sh              # cible : tout lancer en local (ou docker compose up)
pytest tests/                   # cible : tests d'intégration
```

Gestion des dépendances : `requirements.txt` par brique **ou** `pyproject.toml` commun (non tranché).

## Conventions

- Tout en **français** : code commenté, docs, messages de commit, PR. Vocabulaire d'atelier dans l'interface.
- Branches : `<type>/<brique>-<sujet-court>`, types `feat|fix|docs|data|refactor` (ex. `feat/detection-isolation-forest`).
- Commits : courts, au présent, préfixés par la brique : `detection: ajoute le calcul du kurtosis`.
- Jamais de push direct sur `main`. Une PR = un sujet, relue par une personne **d'un autre binôme**, fusion en « Squash and merge ». Remplir `.github/pull_request_template.md`.
- Chaque brique expose une fonction ou une API claire, documentée dans son `README.md`.
- Seuils, chemins et nom du modèle LLM dans la config, jamais en dur.
- Après le **15/01/2027** (gel de l'intégration) : uniquement des corrections de bugs.
- Une décision d'architecture qui engage plusieurs briques = un ADR dans `docs/decisions/` (modèle : `0000-modele.md`).

Règles complètes : `CONTRIBUTING.md`.

## Comment travailler avec Claude dans ce dépôt

- Rester dans le périmètre de la brique demandée ; si un changement touche une autre brique, le signaler plutôt que de le faire.
- Avant d'ajouter une dépendance lourde (GPU, modèle, base vectorielle), vérifier qu'elle tient dans 8 Go de VRAM et fonctionne hors ligne.
- Ne pas inventer de données de banc : utiliser `data/samples/` ou `tests/fixtures/`, ou générer des données synthétiques clairement nommées comme telles.
- Chaque brique peut avoir son propre `CLAUDE.md` pour ses règles spécifiques.
