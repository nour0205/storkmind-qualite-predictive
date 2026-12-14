# Décisions d'architecture (ADR)

Un ADR (*Architecture Decision Record*) garde la trace d'une décision technique : le contexte, les options, le choix et ses conséquences. Utile pour la passation à StorkMind et pour ne pas rediscuter trois fois le même sujet.

## Quand en écrire un

Quand une décision engage plusieurs briques ou sera coûteuse à défaire : format d'échange entre briques, choix du modèle LLM, choix du modèle de détection, gestion des dépendances, mode de lancement…

## Comment

1. Copier `0000-modele.md` en `NNNN-titre-court.md` (numéro suivant, jamais réutilisé).
2. Statut « Proposé », ouvrir une PR `docs/decision-titre-court`.
3. Discussion dans la PR ; à la fusion, statut « Accepté ».
4. On ne modifie pas un ADR accepté : on en écrit un nouveau qui le **remplace**, et on met l'ancien en « Remplacé par NNNN ».

## Index

| N° | Titre | Statut |
|---|---|---|
| [0001](0001-llm-explique-ne-detecte-pas.md) | Le LLM explique, il ne détecte pas | Accepté (cadrage StorkMind) |
