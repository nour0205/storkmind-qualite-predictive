# CLAUDE.md — brique detection (binôme A)

Voir aussi le `CLAUDE.md` racine.

- C'est **la seule brique qui décide d'une alerte**. Rien en aval (règles, LLM) ne doit modifier le score ni le seuil.
- Modèle **non supervisé**, appris sur le normal seul (états « à vide » et « en charge »). Le balourd ne sert qu'à l'évaluation, jamais à l'apprentissage.
- Pipeline indicatif : fenêtres glissantes (ex. 10 s, recouvrement 50 %) → indicateurs temporels (RMS, écart-type, crête, kurtosis), fréquentiels si l'échantillonnage le permet, croisés vibration/courant → Isolation Forest ou One-Class SVM (autoencodeur en option) → score par fenêtre.
- Le seuil se fixe sur un enregistrement normal **non vu à l'entraînement**. Séparer strictement les jeux d'apprentissage, de seuil et d'évaluation.
- Sortie : score d'anomalie par fenêtre, alerte, et **indicateurs en cause** (avec leur écart au normal), transmis à `knowledge/` et `llm/`.
- Mesures à produire pour le rapport : détection du balourd, taux de fausses alertes en charge.
- Pas de modèle entraîné dans Git (`*.pkl`, `*.joblib`, `*.pt`…) : fournir le script qui le régénère et fixer les graines aléatoires.
