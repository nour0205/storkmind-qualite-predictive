# StorkMind — Qualité prédictive

Projet étudiant **CESI × StorkMind (AlsaceTech)**. Un prototype Arduino (ICAM) mesure le **courant**, la **température (PT100)** et la **vibration 3 axes** d'un moteur. L'objectif est de détecter une anomalie (balourd) avec un modèle non supervisé, puis d'en **expliquer** la cause probable avec un petit LLM local et un RAG.

> Le LLM explique, il ne détecte jamais. La détection vient uniquement du modèle de la brique 2.

## Architecture

```
Capteurs (CSV sur carte SD)
   │
   ▼
1. data/       chargement, nettoyage, synchronisation des signaux
   │
   ▼
2. detection/  indicateurs (RMS, kurtosis…) + modèle non supervisé
   │           (Isolation Forest / OC-SVM / autoencodeur) → alerte
   ▼
3. knowledge/  base qualité fictive + règles signaux → causes
   │           + RAG (Docling, recherche hybride, incidents SQLite)
   ▼
4. llm/        LLM local (vLLM, 4-8B en 4 bits) → explication citant la règle
   │
   ▼
backend/ (FastAPI)  ⇄  frontend/ (React) : un écran, mode replay, alerte, cause, export PDF/CSV
```

Tout tourne **en local, hors ligne**, et se lance en **une commande** (voir « Lancer le projet »).

## Arborescence

| Dossier | Contenu | Binôme |
|---|---|---|
| `data/` | Scripts de chargement/synchro. `raw/` et `processed/` ne sont **pas** versionnés. `samples/` : petits extraits anonymisés autorisés | A |
| `detection/` | Features + entraînement / inférence du modèle | A |
| `knowledge/` | Documents, règles signaux → causes, base d'incidents, indexation RAG | B |
| `llm/` | Service LLM local, prompts, génération de l'explication | C |
| `backend/` | API FastAPI qui orchestre les briques | C |
| `frontend/` | Interface React | C |
| `docs/` | Bibliographie, comptes rendus, schémas, décisions | Tous |
| `scripts/` | Lancement en une commande, utilitaires | Chef de projet |
| `tests/` | Tests d'intégration | Tous |

## Lancer le projet

À compléter au fil des briques. Cible : `./scripts/start.sh` (ou `docker compose up`) lance tout en local.

## Calendrier

| Date | Jalon |
|---|---|
| 11/12/2026 | Bibliographie annotée |
| Semaine du 14/12 | Données banc v1 |
| 04/01/2027 | Briques fonctionnelles |
| 15/01/2027 | Gel de l'intégration |
| 22/01/2027 | Soutenance |

## Données : attention, dépôt public

Ce dépôt est **public**. On n'y met **jamais** les données brutes ICAM ou StorkMind, ni de document confidentiel, ni de clé d'API. Les données restent en local dans `data/raw/` (ignoré par Git). Voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Contribuer

Voir [CONTRIBUTING.md](CONTRIBUTING.md).
