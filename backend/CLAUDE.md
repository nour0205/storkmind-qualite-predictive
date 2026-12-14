# CLAUDE.md — brique backend (binôme C)

Voir aussi le `CLAUDE.md` racine.

- API **FastAPI** qui orchestre data → detection → knowledge → llm. Elle appelle les briques par leur interface publique, sans réimplémenter leur logique.
- Fonctions attendues : chargement d'un fichier SD ou du flux série, **mode rejeu**, état courant, alerte (heure, score, indicateurs en cause, lots touchés), explication, question libre, export de la fiche d'alerte en PDF ou CSV.
- Le backend ne doit pas tomber si le LLM est indisponible : l'alerte reste affichée, l'explication est marquée comme manquante.
- Ports et chemins depuis `.env` (`API_PORT`, `DATA_DIR`…). Pas d'appel réseau hors de la machine.
