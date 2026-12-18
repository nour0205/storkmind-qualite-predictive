# Documents internes de l'équipe (n° 20 et suivants)

Ce dossier contient les **gabarits** des documents techniques « internes » du corpus RAG, la **source unique** de leurs valeurs et les scripts qui génèrent leurs figures et leurs PDF. Les PDF sont générés dans `../private/`, à côté des documents publics (n° 10 à 13). On ne modifie jamais un PDF à la main.

Ces documents sont **synthétiques** : rédigés par l'équipe, avec un site, des personnes, des incidents, des réglages et des mesures inventés, sans aucune donnée réelle StorkMind ou ICAM. Cette mention ne figure pas dans les PDF ; elle est tracée ici et dans `../INVENTAIRE.md`. Ne pas les diffuser hors du projet comme des documents réels.

Les **valeurs de plaque du motoréducteur** (0,25 kW, 1 350 tr/min, 0,86 A, i = 6,57…) sont des valeurs de travail : la plaque du moteur du banc n'a pas été relevée. Seuls la désignation SEW WF20 DR63M4, le numéro de série et les roulements viennent du matériel réel.

## Les neuf documents

| PDF généré | N° | Rôle dans le corpus | Ce qu'il teste |
|---|---|---|---|
| `20_REGLES_diagnostic_banc.pdf` | NT-DIAG-01 Rév. B | Règles R-01 à R-12 du banc, **en vigueur** | Texte, tableaux (zones colorées), arbre de décision |
| `21_REGISTRE_incidents_DR63.pdf` | REG-INC-01 Rév. C | 18 fiches d'incident, 12 figures | Récapitulatif sur deux pages sans en-tête répété ; réponses présentes seulement dans les figures |
| `22_PROCEDURE_balourd_banc.pdf` | MO-BAL-01 Rév. B | Équilibrage : essais et quatre lancers | Schémas, diagramme polaire, critères |
| `23_MANUEL_banc_essai.pdf` | MAN-BANC-01 | Moteur, capteurs, câblage, format des données | Schéma de câblage, vue éclatée, tableaux techniques |
| `24_GAMME_controle_qualite_L1.pdf` | GCQ-L1-01 Rév. B | Qualité des cartons, cartes de contrôle | Carte X̄-R (dérive lisible seulement sur la figure) |
| `25_RAPPORT_fiabilite_2026-11.pdf` | RAP-FIA-2026-11 | MTBF, MTTR, Pareto des arrêts | Questions de synthèse, graphiques |
| `26_REGLES_diagnostic_banc_revA.pdf` | NT-DIAG-01 **Rév. A** | **Piège** : révision annulée, seuils différents | Choisir la révision en vigueur |
| `27_REGLES_diagnostic_convoyeurs.pdf` | NT-DIAG-02 | **Piège** : même structure, autres équipements, autres seuils | Reranker, filtre par équipement |
| `28_RAPPORT_intervention_RI-2026-047.pdf` | RI-2026-047 | **Piège** : rapport papier **scanné**, sans couche texte | OCR ; il contredit le registre (0,93 contre 0,88 mm/s) |

Le jeu de questions associé est `../../rag/eval/questions_test_v2.csv`, généré par `questions_v2.py` (32 questions : 9 texte, 9 tableau, 9 figure, 3 multi-documents, 2 sans réponse ; pages calculées sur les PDF générés).

## Organisation

| Fichier | Rôle |
|---|---|
| `donnees/referentiel.yaml` | **Source unique** : site, personnes, moteur, capteurs, seuils par note et par révision, incidents, équilibrage, qualité, fiabilité |
| `referentiel.py` | Charge le YAML, calcule les valeurs dérivées (quatre lancers, carte de contrôle, MTBF…), vérifie la cohérence des incidents avec les règles et avec `rules/regles_diagnostic.yaml`, exporte `incidents/registre_incidents.csv` |
| `figures.py` | Génère les 35 figures dans `../private/_figures/` (spectres, courbes, carte de contrôle, Pareto, schémas) |
| `NN_*.md` | Gabarits Jinja2 des documents : en-tête YAML, texte, `{{ r.… }}` pour les valeurs, `{{ fig(…) }}` et `{{ tab(…) }}` pour les figures et tableaux numérotés |
| `26_…md`, `27_…md` | Réutilisent le gabarit `20_…md` avec un autre jeu de seuils (`jeu: banc_A`, `jeu: conv_A`) |
| `28_…md` | `scan: true` : le PDF est imprimé en images dégradées (rotation, bruit, JPEG), sans couche texte |
| `build_pdf.py` | Vérifie, génère les figures, rend les gabarits et produit les PDF |

`incidents/registre_incidents.csv` est **généré** (lu par `rules/regles.py`) : ne pas l'éditer, modifier `referentiel.yaml`.

Les courbes temporelles reprennent les signaux du simulateur `apps/simulation` (profil DR63M4 construit avec les valeurs du référentiel) lorsqu'il modélise le phénomène (démarrage, session normale) ; les autres (surcharge, phase manquante, refroidissement, tendances) suivent des modèles simples recalés sur les valeurs du registre. Les spectres utilisent les raies 1X sortie (3,42 Hz), 1X moteur (22,5 Hz) et 2X moteur (45 Hz), avec des amplitudes tirées des parts 1X / 2X du registre.

## Règles de modification

1. **Une valeur, un endroit.** Une valeur citée dans un document se modifie dans `referentiel.yaml`, jamais dans un gabarit.
2. **Identifiants stables.** Un identifiant R-xx ou INC-AAAA-NNN garde toujours le même sens.
3. **Règles : référentiel et YAML ensemble.** Un seuil de NT-DIAG-01 en vigueur (`regles_jeux.banc_B`) se reporte aussi dans `rules/regles_diagnostic.yaml` ; `build_pdf.py` s'arrête si les deux diffèrent.
4. **Révision.** Chaque modification diffusée passe à la révision suivante : mettre à jour `revision`, `date` et l'historique (`notes_diag` dans le référentiel pour les notes de règles, en-tête du gabarit pour les autres).
5. **Citations.** `[n, p.X]`, où n renvoie au tableau « Documents de référence » et X est la page du fichier PDF. Les pages du manuel WEG français (n° 10) ont été vérifiées sur le PDF ; celles de Leroy-Somer, ABB et Eduscol viennent de `../INVENTAIRE.md`.
6. **Origine des seuils.** Colonne « Origine » : « Réglage site » ou la référence du document.

## Ajouter un incident

1. Ajouter une entrée dans `incidents:` de `referentiel.yaml` (numéro suivant : INC-2026-019).
2. `python build_pdf.py 21_` : vérifie les règles, régénère le CSV, les figures et le registre. Le script s'arrête si l'incident ne déclenche pas les règles annoncées.

## Régénérer les PDF et l'index

Prérequis : `pandoc`, `pdftoppm` (poppler), Node.js avec le paquet `playwright` (`npm install -g playwright`, puis `npx playwright install chromium`), Python avec `requirements.txt` de ce dossier. Pour les figures issues du simulateur, `apps/simulation` doit être présent.

```bash
cd apps/knowledge/docs/internes
pip install -r requirements.txt
python build_pdf.py                       # tous les documents internes -> ../private/
python referentiel.py                     # contrôles et valeurs calculées, sans générer
cd ../../rag
rm cache/2*                               # Windows : del cache\2*  (sinon l'ancien texte est réindexé)
python ingest.py && python embed.py
```

`ingest.py` désactive l'OCR : le document 28 (scanné) n'a pas de texte tant que l'ingestion multimodale n'active pas l'OCR et la description des figures.

## Relecture avant diffusion

- `build_pdf.py` se termine sans « Registre incohérent ».
- Le cartouche et l'historique des révisions sont à jour.
- Les figures sont lisibles et leurs légendes numérotées.
- `python questions_v2.py` recalcule les pages du jeu de questions v2 (il s’arrête si un marqueur a disparu).
