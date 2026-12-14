# CLAUDE.md — brique data (binôme A)

Voir aussi le `CLAUDE.md` racine.

- Les fichiers bruts vivent dans `data/raw/` et les sorties dans `data/processed/` : **jamais versionnés**. Ne jamais copier leur contenu dans du code, un test ou une doc.
- Sources : CSV de la carte SD (Arduino Mega) et, plus tard, flux série en direct. Le mode rejeu (lecture d'un fichier enregistré) doit marcher sans machine.
- Capteurs : courant (pince + DFRobot SEN0287, en A), température (PT100 + MAX31865, en °C), vibration 3 axes (WitMotion WTVB01 en RS485).
- **À confirmer à la passation** : fréquence d'échantillonnage réelle, et si le WTVB01 sort un signal brut ou des valeurs déjà calculées. Ne pas coder d'hypothèse là-dessus sans la noter dans un ADR.
- Toujours documenter colonnes et unités (livrable StorkMind) et signaler explicitement les trous, doublons et horodatages incohérents plutôt que de les corriger en silence.
- Sortie attendue : une série temporelle synchronisée des 3 capteurs, consommée par `detection/`. Format à figer par ADR.
