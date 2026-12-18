{% set incs = r.incidents %}
---
numero: REG-INC-01
type: Registre
titre: Registre des incidents des motoréducteurs DR63
revision: "C"
date: "15/12/2026"
equipement: "BANC-ICAM-01, MR-L1-01, MR-L1-02, MR-L1-03"
redige: "{{ r.personnes.maintenance.nom }} ({{ r.site.service_maintenance }})"
verifie: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
approuve: "{{ r.personnes.qualite.nom }} ({{ r.personnes.qualite.role }})"
diffusion: "{{ r.site.service_maintenance }}, {{ r.site.service_methodes }}, {{ r.site.service_qualite }}"
revisions:
  - ["A", "01/10/2026", "Création. Incidents INC-2026-001 à INC-2026-006.", "{{ r.personnes.maintenance.nom }}"]
  - ["B", "01/12/2026", "Ajout des incidents INC-2026-007 à INC-2026-014.", "{{ r.personnes.maintenance.nom }}"]
  - ["C", "15/12/2026", "Ajout des incidents INC-2026-015 à INC-2026-018.", "{{ r.personnes.maintenance.nom }}"]
---

# Registre des incidents des motoréducteurs DR63

## 1. Objet

Ce registre consigne les incidents détectés par la surveillance des motoréducteurs DR63 : symptômes, valeurs mesurées, règles déclenchées, cause retenue, actions et conséquences sur la qualité des lots. Chaque incident porte un identifiant INC-AAAA-NNN qui ne change pas. Les règles appliquées sont celles de NT-DIAG-01 pour le banc d'essai et de NT-DIAG-02 pour les convoyeurs de la ligne L1.

## 2. Équipements suivis

{{ tab("Équipements suivis") }}
| Repère | Désignation | Installation | Charge entraînée | Note de diagnostic |
|---|---|---|---|---|
{% for e in r.equipements %}
| {{ e.repere }} | {{ r.moteur.constructeur }} {{ r.moteur.designation }}{% if e.repere.startswith('BANC') %}, n° {{ r.moteur.numero_serie_banc }}{% endif %} | {{ e.installation }} | {{ e.charge }} | {{ e.notes }} |
{% endfor %}

## 3. Valeurs de référence d'exploitation

{{ tab("Valeurs de référence d'exploitation") }}
| Régime | Vibration radiale (mm/s RMS) | Courant (A) | Température de carcasse (°C) |
|---|---|---|---|
| À vide | {{ r.reference_exploitation.a_vide.vib | fr(2) }} | {{ r.reference_exploitation.a_vide.courant | fr(2) }} | {{ r.reference_exploitation.a_vide.temperature }} |
| En charge | {{ r.reference_exploitation.en_charge.vib | fr(2) }} | {{ r.reference_exploitation.en_charge.courant | fr(2) }} | {{ r.reference_exploitation.en_charge.temperature }} |

Ces valeurs sont les médianes des enregistrements sains. Elles sont révisées après toute modification de la machine, de la charge ou du produit (voir INC-2026-013).

## 4. Codification

{{ tab("Codification des fiches") }}
| Champ | Valeurs |
|---|---|
| Statut | **Hypothèse** : cause non vérifiée. **Confirmé** : cause vérifiée sur la machine. **Rejeté** : fausse alerte. |
| Gravité | **1** : sans arrêt de production ou essai. **2** : arrêt de moins d'une heure. **3** : arrêt d'une heure ou plus, ou risque de casse. |
| Zone | Zone de sévérité vibratoire ISO 10816-1, classe I (règle R-01) : A, B, C, D |
| Règles | Identifiants R-xx de la note de diagnostic de l'équipement |
| Part 1X / 2X | Part de l'énergie vibratoire à 1 ou 2 fois la fréquence de rotation (0 à 1) |
| Spectres | Vitesse vibratoire radiale, axe X, 0 à 50 Hz. 1X moteur : {{ r.moteur.frequence_1x_moteur_hz | fr(1) }} Hz ; 2X moteur : {{ r.moteur.frequence_2x_moteur_hz | fr(0) }} Hz ; 1X arbre de sortie : {{ r.moteur.frequence_1x_sortie_hz | fr(2) }} Hz |

## 5. Récapitulatif des incidents

{{ tab("Récapitulatif des incidents INC-2026-001 à INC-2026-018") }}
<table class="recap">
<tr><td class="th">N°</td><td class="th">Date</td><td class="th">Équipement</td><td class="th">Symptômes</td><td class="th">Règles</td><td class="th">Zone</td><td class="th">Statut</td><td class="th">Grav.</td><td class="th">Arrêt (min)</td></tr>
{% for i in incs %}
<tr><td style="white-space:nowrap">{{ i.id }}</td><td>{{ i.date_fr }}</td><td>{{ i.equipement }}</td><td>{{ i.symptomes }}</td><td>{{ i.regles_declenchees | replace('+', ' + ') }}</td><td class="c">{{ i.zone_iso or '—' }}</td><td>{{ i.statut | capitalize }}</td><td class="c">{{ i.gravite }}</td><td class="c">{{ i.duree_arret_min }}</td></tr>
{% endfor %}
</table>

## 6. Fiches d'incident

{% for i in incs %}
{{ "\n" }}
### {{ i.id }} — {{ i.libelle }} ({{ i.equipement }}) {.fiche}

{{ tab("Identification de l'incident " ~ i.id) }}
| Date et heure | Équipement | Régime | Intervenant | Statut | Gravité |
|---|---|---|---|---|---|
| {{ i.date_fr }}, {{ i.heure }} | {{ i.equipement }} | {{ i.regime_fr }}, depuis {{ i.duree_regime_min }} min | {{ i.intervenant_nom }} | {{ i.statut | capitalize }} | {{ i.gravite }} |

**Symptômes** : {{ i.symptomes }}.

{{ tab("Mesures de la fenêtre de détection, " ~ i.id) }}
| Grandeur | vib_rad | vib_ax | Part 1X | Part 2X | Saut | i_rms | t_carc | Score |
|---|---|---|---|---|---|---|---|---|
| Mesure | {{ i.vib_rad | fr }} mm/s | {{ i.vib_ax | fr }} mm/s | {{ i.ratio_1x | fr }} | {{ i.ratio_2x | fr }} | {{ i.saut_vib | fr }} mm/s | {{ i.i_rms | fr }} A | {{ i.t_carc | fr }} °C | {{ i.score_anomalie | fr }} |
| Référence | {{ i.ref_vib | fr(2) }} mm/s | — | — | — | — | {{ i.ref_i | fr(2) }} A | {{ i.ref_t | fr(0) }} °C | — |

**Règles déclenchées** ({{ i.note }}) : {{ i.regles_declenchees | replace('+', ', ') }}{% if i.zone_iso %} ; zone {{ i.zone_iso }}{% endif %}.

**Cause retenue** : {{ i.cause_retenue }}.

**Action** : {{ i.action }}. Durée d'arrêt : {{ i.duree_arret_min }} min.{% if i.vib_apres is not none and not i.regles_declenchees.startswith('R-10') %} Vibration radiale après intervention : {{ i.vib_apres | fr }} mm/s RMS.{% endif %}

**Impact qualité** : {{ i.impact_qualite }}.
{% if i.figure is defined %}
{% if i.figure.type == 'spectre' %}
{{ fig("inc_" ~ i.id[-3:], "Spectre de vitesse vibratoire avant et après intervention, " ~ i.id) }}
{% elif i.figure.type == 'courbe' %}
{{ fig("inc_" ~ i.id[-3:], "Courant et température de carcasse relevés pendant l'incident " ~ i.id) }}
{% elif i.figure.type == 'saut' %}
{{ fig("inc_" ~ i.id[-3:], "Vitesse vibratoire radiale autour de l'incident " ~ i.id) }}
{% else %}
{{ fig("inc_" ~ i.id[-3:], "Tendance journalière de la vibration et de la température avant l'incident " ~ i.id) }}
{% endif %}
{% endif %}
{% endfor %}
