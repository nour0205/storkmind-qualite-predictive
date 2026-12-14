# CLAUDE.md — brique frontend (binôme C)

Voir aussi le `CLAUDE.md` racine.

- **Un seul écran**, compris par un régleur en 10 s, en vocabulaire d'atelier.
- Contenu : courbes des 3 capteurs, état en clair (à vide, en charge, balourd), alerte (heure, score, indicateurs en cause, lots touchés), cause probable avec règle citée et vérifications, question libre, export PDF/CSV.
- Fonctionne **hors ligne** : pas de CDN, de police ou de script chargé depuis Internet ; tout est empaqueté.
- Ne parle qu'au `backend/`, jamais directement au LLM ni aux fichiers de données.
