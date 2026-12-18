{% set f = r.fia %}{% set nov = f.nov %}{% set oct = f.oct %}
---
numero: "{{ r.fiabilite.numero }}"
type: Rapport mensuel
titre: "Rapport mensuel de fiabilité de la ligne L1 — {{ r.fiabilite.mois }}"
revision: "A"
date: "04/12/2026"
equipement: "Ligne de conditionnement L1 — convoyeurs MR-L1-01 à MR-L1-03 ; banc BANC-ICAM-01"
redige: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
verifie: "{{ r.personnes.maintenance.nom }} ({{ r.personnes.maintenance.role }})"
approuve: "{{ r.personnes.maintenance.nom }} ({{ r.personnes.maintenance.role }})"
diffusion: "Direction du site, production, {{ r.site.service_maintenance }}, {{ r.site.service_qualite }}"
revisions:
  - ["A", "04/12/2026", "Rapport de {{ r.fiabilite.mois }}.", "{{ r.personnes.methodes.nom }}"]
---

# Rapport mensuel de fiabilité de la ligne L1 — {{ r.fiabilite.mois }}

## 1. Synthèse

En {{ r.fiabilite.mois }}, la ligne L1 a été ouverte {{ nov.heures_ouverture }} heures. Les arrêts, toutes causes confondues, ont totalisé {{ nov.arret_ligne_min }} minutes, soit une disponibilité de {{ (100 * nov.dispo_ligne) | fr(2) }} %. Les motoréducteurs des convoyeurs ont connu {{ nov.pannes }} pannes ({{ nov.incidents | join(', ') }}), pour {{ nov.arret_min }} minutes d'arrêt. Leur MTBF passe de {{ oct.mtbf_h | round | int }} h en octobre à {{ nov.mtbf_h | round | int }} h en novembre.

Les causes d'arrêt de la ligne restent dominées par les aléas de production (cartons, formats) plutôt que par les pannes d'équipement. Deux actions correctives issues du registre des incidents ont été soldées.

**Définitions.** MTBF = heures d'ouverture × nombre de motoréducteurs / nombre de pannes. MTTR = durée d'arrêt / nombre de pannes. Disponibilité de la ligne = 1 − arrêts / heures d'ouverture. Une panne est un incident confirmé du registre REG-INC-01 sur un convoyeur, avec arrêt ; les essais du banc et les fausses alertes n'en sont pas.

## 2. Disponibilité

{{ fig("fia_dispo", "Disponibilité mensuelle de la ligne L1, de juin à novembre 2026", 85) }}

{{ tab("Comparaison au mois précédent") }}
| Indicateur | Octobre | Novembre |
|---|---|---|
| Heures d'ouverture | {{ oct.heures_ouverture }} | {{ nov.heures_ouverture }} |
| Arrêts de la ligne, toutes causes (min) | {{ oct.arret_ligne_min }} | {{ nov.arret_ligne_min }} |
| Disponibilité de la ligne | {{ (100 * oct.dispo_ligne) | fr(2) }} % | {{ (100 * nov.dispo_ligne) | fr(2) }} % |
| Pannes des motoréducteurs | {{ oct.pannes }} | {{ nov.pannes }} |
| Arrêt dû aux motoréducteurs (min) | {{ oct.arret_min }} | {{ nov.arret_min }} |
| MTBF des motoréducteurs (h) | {{ oct.mtbf_h | round | int }} | {{ nov.mtbf_h | round | int }} |
| MTTR des motoréducteurs (min) | {{ oct.mttr_min | round | int }} | {{ nov.mttr_min | round | int }} |

## 3. Arrêts du mois

{{ fig("fia_semaines", "Nombre d'arrêts de la ligne L1 par semaine, novembre 2026", 80) }}

{{ tab("Pannes des motoréducteurs en novembre (détail dans REG-INC-01)") }}
| Incident | Date | Équipement | Cause retenue | Règle | Arrêt (min) |
|---|---|---|---|---|---|
{% for i in r.incidents if i.id in nov.incidents %}
| {{ i.id }} | {{ i.date_fr }} | {{ i.equipement }} | {{ i.cause_retenue }} | {{ i.regles_declenchees | replace('+', ' + ') }} | {{ i.duree_arret_min }} |
{% endfor %}

Les autres alertes du mois sur le banc d'essai (INC-2026-010, INC-2026-012, INC-2026-014) et l'alerte INC-2026-013 sur MR-L1-01, due à un changement de produit, ne sont pas comptées comme des pannes.

## 4. Analyse des causes

{{ fig("fia_pareto", "Pareto des causes d'arrêt de la ligne L1 en nombre d'arrêts, novembre 2026") }}

{{ fig("fia_camembert", "Répartition du temps d'arrêt de la ligne L1 par cause, novembre 2026", 85) }}

La comparaison des deux figures montre que la cause la plus fréquente n'est pas celle qui coûte le plus de temps d'arrêt : les actions sont donc ciblées sur les deux.

## 5. Indicateurs des motoréducteurs

{{ tab("Indicateurs par motoréducteur, septembre à novembre 2026 (" ~ f.h_sep_nov ~ " h d'ouverture)") }}
| Équipement | Pannes | Arrêt cumulé (min) | MTBF (h) | MTTR (min) | Disponibilité |
|---|---|---|---|---|---|
{% for k, e in f.par_equipement.items() %}
| {{ k }} | {{ e.pannes }} | {{ e.arret_min }} | {{ e.mtbf_h | round | int }} | {{ e.mttr_min | round | int }} | {{ (100 * e.dispo) | fr(2) }} % |
{% endfor %}

{{ fig("fia_mtbf", "Évolution mensuelle du MTBF des motoréducteurs de la ligne L1", 85) }}

La surveillance vibratoire est en service depuis septembre. Les mois de juin à août proviennent de la GMAO.

## 6. Banc d'essai

Le banc a servi en novembre aux essais de balourd de niveaux 2 et 3 (MO-BAL-01). L'essai de niveau 3 a atteint la zone D et a été arrêté ; ce niveau est retiré du plan d'essai.

{{ fig("fia_vib_banc", "Vibration radiale maximale journalière du banc BANC-ICAM-01, septembre à novembre 2026") }}

## 7. Plan d'actions

{{ tab("Plan d'actions") }}
| Action | Responsable | Échéance | Statut |
|---|---|---|---|
{% for a_ in r.fiabilite.actions %}
| {{ a_.action }} | {{ a_.responsable }} | {{ a_.echeance }} | {{ a_.statut }} |
{% endfor %}
