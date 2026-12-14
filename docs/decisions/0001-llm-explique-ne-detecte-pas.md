# 0001 — Le LLM explique, il ne détecte pas

- **Statut** : Accepté (règle posée dans le cadrage StorkMind)
- **Date** : 2026-12-14 (formalisation)
- **Décideurs** : StorkMind, équipe
- **Briques concernées** : detection, llm, backend

## Contexte

Le démonstrateur doit détecter un balourd sur un banc moteur et en expliquer la cause. Un LLM pourrait techniquement recevoir les signaux et « juger » s'ils sont anormaux, mais ses sorties sont peu reproductibles, difficiles à évaluer (taux de fausses alertes) et coûteuses à faire tourner sur ~8 Go de VRAM.

## Options envisagées

1. **Détection par modèle non supervisé, explication par LLM** : mesurable, reproductible, le LLM n'a que du texte et des chiffres agrégés à reformuler.
2. **Détection et explication par le LLM** : un seul composant, mais non mesurable proprement et sujet aux hallucinations.

## Décision

Option 1. La décision d'alerte vient uniquement de `detection/` (indicateurs + modèle non supervisé + seuil). Le LLM reçoit l'alerte, les indicateurs en cause et le contexte de `knowledge/`, et produit une explication qui cite une règle.

## Conséquences

- Les performances de détection se mesurent sans le LLM.
- Si le LLM est indisponible, l'alerte reste valable et affichée.
- Le prompt doit interdire au LLM de contredire ou de requalifier l'alerte.

## Références

Support de cadrage « Qualité prédictive projet CESI × StorkMind », diapositive 5.
