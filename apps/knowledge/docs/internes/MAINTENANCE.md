# Documents internes de l'équipe (n° 20 et suivants)

Ce dossier contient les **sources** des documents techniques rédigés par l'équipe projet : notes, registres, procédures. Les PDF indexés par le RAG sont **générés** à partir de ces sources dans `../private/`, à côté des documents publics (n° 10 à 13). On ne modifie jamais un PDF à la main.

Ces documents sont **synthétiques** : rédigés par l'équipe, avec des incidents et des réglages inventés, sans aucune donnée réelle StorkMind ou ICAM. Cette mention ne figure pas dans les PDF ; elle est tracée ici et dans `../INVENTAIRE.md`. Ne pas les diffuser hors du projet comme des documents réels.

## Documents actuels (révision A, 16/12/2026, à refaire)

| PDF généré | N° | Source à modifier | Autre fichier lié |
|---|---|---|---|
| `20_REGLES_diagnostic_banc.pdf` | NT-DIAG-01 | `20_REGLES_diagnostic_banc.md` | `../../rules/regles_diagnostic.yaml` (version lue par le moteur de règles) |
| `21_REGISTRE_incidents_DR63.pdf` | REG-INC-01 | `../../incidents/registre_incidents.csv` | `21_REGISTRE_incidents_DR63.md` (généré depuis le CSV, ne pas éditer) |
| `22_PROCEDURE_balourd_banc.pdf` | MO-BAL-01 | `22_PROCEDURE_balourd_banc.md` | — |

Ces trois documents vont être réécrits. Leurs tableaux « Documents de référence » renvoient encore à l'ancien corpus anglais (n° 01 à 08) et à deux fiches du banc qui ne sont pas dans le dépôt : à corriger lors de la réécriture.

## Ajouter un document

1. Créer `NN_TITRE_court.md` dans ce dossier (NN = numéro suivant, à partir de 23), avec un bloc d'en-tête :
   ```yaml
   ---
   numero: MO-XXX-01
   type: Mode opératoire
   titre: Titre complet du document
   revision: A
   date: 18/12/2026
   equipement: BANC-ICAM-01
   redige: Équipe projet CESI
   verifie: —
   approuve: —
   diffusion: Équipe projet, maintenance, qualité
   revisions:
     - [A, 18/12/2026, Création., Équipe projet]
   ---
   ```
2. Le corps commence par un titre `# …`, puis des sections `## 1. …` : elles forment le sommaire de la page de garde.
3. `python build_pdf.py NN_` génère le PDF dans `../private/`, puis réindexer (voir plus bas).
4. Ajouter le document dans `../INVENTAIRE.md`.

## Règles de modification

1. **Identifiants stables.** Un identifiant R-xx ou INC-AAAA-NNN garde toujours le même sens. On n'en réutilise jamais un. Une règle supprimée reste listée avec la mention « Supprimée en rév. X ».
2. **Règles : document et YAML ensemble.** Toute modification d'une condition ou d'un seuil dans `20_…md` est reportée dans `rules/regles_diagnostic.yaml`, et inversement.
3. **Révision.** Chaque modification diffusée passe à la révision suivante (A → B → C) : mettre à jour `revision`, `date` et ajouter une ligne dans `revisions`. Mettre entre guillemets un texte qui contient « : ».
4. **Citations.** Les références s'écrivent `[n, p.X]`, où n renvoie au tableau « Documents de référence » et X est la page du fichier PDF cité.
5. **Origine des seuils.** Dans les tableaux de règles, la colonne « Origine » vaut « Norme [n, p.X] » ou « Réglage site ».

## Ajouter un incident

1. Ajouter une ligne dans `apps/knowledge/incidents/registre_incidents.csv` (séparateur `;`, UTF-8, pas de `;` dans les textes). Numéro suivant : INC-2026-019.
2. Vérifier la cohérence avec les règles : `cd ../../rules && python regles.py`. Chaque ligne doit afficher `OK`.
3. `python build_pdf.py 21_` régénère le Markdown du registre puis son PDF.

## Régénérer les PDF et l'index

Prérequis : `pandoc`, Node.js avec le paquet `playwright` (`npm install -g playwright`, puis `npx playwright install chromium`), Python avec `pyyaml`.

```bash
cd apps/knowledge/docs/internes
python build_pdf.py                       # tous les documents internes -> ../private/
cd ../../rag
# supprimer le cache Docling des documents modifiés, sinon l'ancien texte est réindexé :
rm cache/2*                               # Windows : del cache\2*
python ingest.py && python embed.py
```

## Relecture avant diffusion

- Le PDF s'ouvre, le cartouche et l'historique des révisions sont à jour.
- Les tableaux ne sont pas coupés de façon illisible.
- `regles.py` affiche 18/18 (ou le nouveau total) incidents cohérents.
- L'évaluation ne baisse pas sans explication.
