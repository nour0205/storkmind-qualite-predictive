# StorkMind — Qualité prédictive

Projet étudiant **CESI × StorkMind (AlsaceTech)**. Un prototype Arduino (ICAM) mesure le **courant**, la **température (PT100)** et la **vibration 3 axes** d'un moteur. L'objectif est de détecter une anomalie (balourd) avec un modèle non supervisé, puis d'en **expliquer** la cause probable avec un petit LLM local et un RAG.

> Le LLM explique, il ne détecte jamais. La détection vient uniquement du modèle de la brique 2.

## Prérequis

- Docker Desktop avec Docker Compose.
- Un GPU NVIDIA compatible pour utiliser vLLM.
- WSL 2 pour l'accélération GPU sous Windows.

Toutes les commandes doivent être exécutées depuis la racine du projet.

## 1. Mode normal

Démarre le frontend React, l'API Flask et la base SQLite destinée aux acquisitions réelles.

```powershell
docker compose up -d --build
```

## 2. Mode émulateur

Démarre l'application, l'émulateur Arduino et le module d'acquisition.

```powershell
docker compose -f compose.yaml -f compose.emulator.yaml up -d --build
```

Par défaut, l'émulateur simule un moteur à vide, une mise en charge après 10 secondes et un balourd après 30 secondes.

### Configurer le scénario

Les scénarios disponibles sont `normal` et `balourd`.

```powershell
$env:EMULATOR_SCENARIO = "normal"
$env:EMULATOR_SEED = "42"

docker compose -f compose.yaml -f compose.emulator.yaml up -d
```

### Données simulées

- Acquisition vibratoire à 1 000 Hz.
- Transmission des indicateurs à 5 Hz.
- Signaux bruts archivés dans `data/simulated/`.
- Base SQLite dédiée aux simulations.

## 3. Mode normal avec vLLM

```powershell
docker compose --profile ai up -d --build
```

## 4. Mode émulateur avec vLLM

```powershell
docker compose -f compose.yaml -f compose.emulator.yaml --profile ai up -d --build
```

Le premier démarrage de vLLM nécessite le téléchargement
de l'image Docker et des poids du modèle.

## Accéder à l'application

- Dashboard — http://localhost:5173
- État de l'API — http://localhost:5173/api/health
- Dernières mesures — http://localhost:5173/api/measurements

## Consulter les logs

### Application

```powershell
docker compose logs -f web api
```

### Émulateur et acquisition

```powershell
docker compose -f compose.yaml -f compose.emulator.yaml logs -f emulator acquisition
```

### vLLM

```powershell
docker compose logs -f vllm
```

## Arrêter l'application

### Mode normal

```powershell
docker compose --profile ai down
```

### Mode émulateur

```powershell
docker compose -f compose.yaml -f compose.emulator.yaml --profile ai down
```

Arrêter le mode actif avant d'en démarrer un autre.

Les bases SQLite et les signaux enregistrés sont conservés
après l'arrêt des conteneurs.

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