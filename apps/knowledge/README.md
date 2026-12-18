# knowledge

Brique 3 : base de connaissances du diagnostic.

```
apps/knowledge/
├── docs/
│   ├── INVENTAIRE.md      <- liste des documents, sources, licences
│   ├── internes/          <- sources des documents internes de l'équipe (n° 20+) et leur générateur de PDF
│   └── private/           <- PDF du corpus (publics n° 10-13 et internes générés), NON versionnés
├── rules/                 <- règles signaux -> cause -> action (YAML) et moteur de règles
├── incidents/             <- registre des incidents (CSV, source de vérité du document n° 21)
└── rag/                   <- ingestion, embeddings, recherche et évaluation du RAG
```

## Utilisation

```bash
# 1. Générer les PDF des documents internes dans docs/private/ (voir docs/internes/MAINTENANCE.md)
cd docs/internes && python build_pdf.py
# 2. Vérifier que les incidents du registre déclenchent bien les règles annoncées
cd ../../rules && python regles.py
# 3. Indexer le corpus et évaluer (voir rag/README.md)
cd ../rag && python ingest.py && python embed.py && python eval_retrieval.py --questions eval/questions_test_fr_v0.csv
```

Le moteur de règles décide quelles règles R-xx sont déclenchées ; le LLM ne fait que les expliquer en citant la règle et les documents.
