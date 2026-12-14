# CLAUDE.md — brique knowledge (binôme B)

Voir aussi le `CLAUDE.md` racine.

- La **base qualité est fictive** (scénario : le moteur entraîne une broche d'usinage). Elle se génère par script, versionné ; la base SQLite produite ne l'est pas.
- Règles signaux → causes → vérifications dans `rules/`, chacune avec un **identifiant stable** (ex. `R-03`) que le LLM cite. Ne jamais renuméroter une règle existante.
- Exemples de règles du sujet : balourd → vibration ↑ → Ra ↑ → pièces non conformes ; surcharge → courant ↑ → risque dimensionnel.
- `incidents/` : base d'incidents SQLite. `docs/` : documents à indexer. `docs/private/` et les PDF sont ignorés par Git : rien de confidentiel ici.
- RAG : Docling pour l'extraction, recherche hybride (lexicale + vectorielle), embeddings sur CPU. Les index (`vector_store/`, `*.faiss`…) ne sont pas versionnés : documenter la commande qui les reconstruit.
- Livrable : 10 questions test avec la réponse attendue, réutilisées pour évaluer la brique `llm/`.
