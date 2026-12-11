# Règles de contribution

Des règles simples pour travailler à 7 sans se marcher dessus.

## 1. Ne jamais pousser directement sur `main`

`main` doit toujours fonctionner. On travaille sur une branche, puis on ouvre une pull request (PR).

## 2. Nommer les branches

`<type>/<brique>-<sujet-court>`

- types : `feat` (nouveauté), `fix` (correction), `docs`, `data`, `refactor`
- briques : `data`, `detection`, `knowledge`, `llm`, `backend`, `frontend`

Exemples : `feat/detection-isolation-forest`, `fix/data-synchro-horodatage`, `docs/biblio-binome-b`.

## 3. Messages de commit

Courts, au présent, en français : `detection: ajoute le calcul du kurtosis`.

## 4. Pull requests

- Une PR = un sujet. Petite, c'est mieux.
- Décrire ce qui change et comment le tester.
- **Une relecture par une personne d'un autre binôme** avant de fusionner.
- Fusionner en « Squash and merge », puis supprimer la branche.

## 5. Données et secrets (dépôt public)

- Interdit : données brutes ICAM/StorkMind, documents confidentiels, clés d'API, fichiers `.env`.
- Les données restent dans `data/raw/` et `data/processed/` (ignorés par Git).
- Seuls de petits extraits **anonymisés et validés** vont dans `data/samples/`.
- Pas de modèles entraînés ni de poids de LLM dans Git (trop lourds) : documenter comment les régénérer.
- En cas d'erreur (secret poussé), prévenir tout de suite le chef de projet : un `git rm` ne suffit pas, l'historique garde le fichier.

## 6. Code

- Python 3.11+, dépendances dans `requirements.txt` de chaque brique (ou un `pyproject.toml` commun).
- Chaque brique expose une fonction ou une API claire, documentée dans son `README.md`.
- Après le **15/01/2027** (gel de l'intégration) : uniquement des corrections de bugs.

## 7. Suivi

Les tâches vivent dans les **Issues** GitHub, avec une étiquette par brique. Assignez-vous avant de commencer.
