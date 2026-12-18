{% set q = r.qualite %}{% set s = r.spc %}
---
numero: "{{ q.numero }}"
type: Gamme de contrôle
titre: "Gamme de contrôle qualité de la ligne de conditionnement L1"
revision: "B"
date: "21/09/2026"
equipement: "Ligne de conditionnement L1 — poste de collage et de fermeture (convoyeur MR-L1-02)"
redige: "{{ r.personnes.qualite.nom }} ({{ r.personnes.qualite.role }})"
verifie: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
approuve: "{{ r.personnes.qualite.nom }} ({{ r.personnes.qualite.role }})"
diffusion: "{{ r.site.service_qualite }}, production ligne L1, {{ r.site.service_maintenance }}"
revisions:
  - ["A", "03/08/2026", "Création.", "{{ r.personnes.qualite.nom }}"]
  - ["B", "21/09/2026", "Ajout du point CQ-06 (vibration du convoyeur de fermeture) et des cartes de contrôle de la période du 17/08 au 11/09 (incident INC-2026-001).", "{{ r.personnes.qualite.nom }}"]
---

# Gamme de contrôle qualité de la ligne de conditionnement L1

## 1. Objet

Cette gamme fixe les contrôles réalisés sur les cartons fermés en sortie du poste de collage de la ligne L1 : caractéristiques contrôlées, tolérances, moyens, fréquences, et réaction en cas de dérive. Elle relie la qualité des cartons à l'état du convoyeur de fermeture MR-L1-02, dont la vibration est surveillée en continu (note NT-DIAG-02).

## 2. Points de contrôle

{{ tab("Points de contrôle du carton fermé") }}
| Point | Caractéristique | Cible | Tolérance | Moyen | Fréquence | Classe |
|---|---|---|---|---|---|---|
{% for p_ in q.points %}
| {{ p_.id }} | {{ p_.caracteristique }} | {{ p_.cible }} | {{ p_.tolerance }} | {{ p_.moyen }} | {{ p_.frequence }} | {{ p_.classe }} |
{% endfor %}

Un défaut **critique** entraîne le blocage du lot. Un défaut **majeur** entraîne un contrôle renforcé. Un défaut **mineur** est enregistré sans action immédiate.

## 3. Plan d'échantillonnage

{{ tab("Plan d'échantillonnage") }}
| Taille du lot | Prélèvement | Moment |
|---|---|---|
{% for e in q.echantillonnage %}
| {{ e.taille_lot }} | {{ e.prelevement }} | {{ e.moment }} |
{% endfor %}

Un lot correspond à une journée de production ; il est identifié L-AAMM-JJ (exemple : L-2609-08 pour le 8 septembre 2026).

## 4. Réaction aux signaux des cartes de contrôle

{{ tab("Règles de réaction") }}
| Signal sur la carte | Réaction |
|---|---|
{% for x in q.reaction %}
| {{ x.regle }} | {{ x.reaction }} |
{% endfor %}

Toute réaction est tracée dans le cahier de ligne avec le numéro de lot. Si une alerte machine est ouverte sur la ligne au même moment, le numéro d'incident REG-INC-01 est reporté dans le cahier.

## 5. Carte de contrôle de l'effort d'arrachement (CQ-01)

La carte X̄-R suit l'effort d'arrachement du rabat collé, sur {{ s.mesures[0] | length }} cartons par lot. Les limites de contrôle sont calculées sur les {{ s.nb_base }} premiers lots de la période, réputés sous contrôle.

{{ tab("Limites de la carte de contrôle CQ-01") }}
| Carte | Limite inférieure (LCI) | Ligne centrale (LC) | Limite supérieure (LCS) |
|---|---|---|---|
| Moyennes X̄ (N) | {{ s.lim.lci | fr(2) }} | {{ s.lim.lc | fr(2) }} | {{ s.lim.lcs | fr(2) }} |
| Étendues R (N) | {{ s.lim.r_lci | fr(2) }} | {{ s.lim.r_lc | fr(2) }} | {{ s.lim.r_lcs | fr(2) }} |

{{ fig("cq_xbar_r", "Carte de contrôle X̄-R de l'effort d'arrachement du rabat, lots du 17/08 au 11/09/2026") }}

**Analyse de la période** : la carte a signalé une dérive de l'effort d'arrachement avant l'arrêt du convoyeur de fermeture pour balourd du plateau d'entraînement (INC-2026-001, 08/09/2026). Après le nettoyage du plateau, l'effort est revenu à son niveau habituel. Le lot L-2609-08 a été placé en contrôle renforcé (2,1 % de cartons mal fermés).

## 6. Capabilité

{{ tab("Capabilité de CQ-01 sur la période de référence") }}
| Indicateur | Valeur |
|---|---|
| Nombre de mesures | {{ s.nb_base * (s.mesures[0] | length) }} |
| Moyenne | {{ s.lim.lc | fr(2) }} N |
| Écart-type estimé (R̄ / d2) | {{ s.sigma_est | fr(2) }} N |
| Limite inférieure de spécification | {{ s.lsi | fr(0) }} N |
| Cpk (unilatéral) | {{ s.cpk | fr(2) }} |
| Objectif | Cpk ≥ 1,33 |

{{ fig("cq_capabilite", "Histogramme de l'effort d'arrachement sur la période de référence", 85) }}

## 7. Température de la colle (CQ-05)

La température du fondoir est relevée à chaque lot. Aucune dérive n'a été observée sur la période.

{{ fig("cq_temperature", "Température de la colle thermofusible relevée à chaque lot (tolérance 155 à 175 °C)") }}
