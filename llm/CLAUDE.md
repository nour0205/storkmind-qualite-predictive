# CLAUDE.md — brique llm (binôme C)

Voir aussi le `CLAUDE.md` racine.

- **Le LLM explique, il ne détecte jamais.** Il reçoit l'alerte et les indicateurs de `detection/` et le contexte de `knowledge/` ; il ne reçoit pas les signaux bruts pour les juger.
- Toute explication cite la règle (ex. « règle R-03 ») et donne des preuves chiffrées issues de l'alerte. Si aucune règle ne correspond, le dire plutôt que d'inventer une cause.
- Service local via **vLLM**, modèle 4-8B quantifié 4 bits qui tient dans ~8 Go de VRAM (contexte et cache KV compris). Nom du modèle et port dans `.env` (`LLM_MODEL`, `LLM_PORT`).
- Aucun appel réseau sortant à l'exécution. Pas de poids de modèle dans Git : documenter comment les télécharger avant la démo.
- Prompts versionnés dans des fichiers (pas en dur dans le code) : ce sont des livrables StorkMind.
- Format de sortie cible : cause probable, preuves, règle citée, vérifications à faire, en vocabulaire d'atelier.
