# StorkMind — Qualité prédictive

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