# Lancer StorkMind

## Démarrage avec Docker

1. Ouvrir **Docker Desktop** et attendre que le moteur soit démarré.
2. Ouvrir PowerShell **à la racine du dépôt**, dans le dossier qui contient `compose.yaml`.
3. Lancer l’application :

```powershell
docker compose up -d --build
docker compose ps
```

Quand `web` et `api` sont tous les deux **Up**, ouvrir [http://localhost:5173](http://localhost:5173).

**Vérifier que l’API répond** :

```powershell
Invoke-RestMethod http://localhost:5173/api/health
```

Résultat attendu : `status: ok`.

## Activer le chatbot local

Cette étape nécessite un GPU NVIDIA accessible à Docker. Sur Windows, utiliser Docker Desktop avec le moteur WSL 2.

```powershell
docker compose --profile ai up -d
docker compose logs -f vllm
```

Le premier lancement télécharge l’image vLLM et les poids du modèle. Attendre la fin du chargement avant de tester le chatbot. `Ctrl+C` quitte l’affichage des journaux.

## Arrêter le projet

```powershell
docker compose --profile ai down
```

Les données SQLite sont conservées.

## Dépannage rapide

- **La page ne s’ouvre pas** : vérifier l’état des services avec `docker compose ps`, puis consulter `docker compose logs --tail 50 web api`.
- **Docker répond avec une erreur 500** : lancer `docker version`. Attendre que Docker Desktop soit prêt et que la section `Server` s’affiche avant de relancer Compose.
- **Le port 5173 est déjà utilisé** : arrêter le serveur Vite lancé dans un autre terminal, puis relancer Compose.