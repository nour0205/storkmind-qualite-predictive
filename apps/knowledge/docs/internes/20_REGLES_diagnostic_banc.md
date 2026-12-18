{% set jeu = p.jeu if p.jeu is defined else 'banc_B' %}
{% set s = r.regles_jeux[jeu] %}
{% set n = r.notes_diag[jeu] %}
{% set conv = jeu.startswith('conv') %}
{% set w = r.docs_publics.weg %}{% set ls = r.docs_publics.leroy %}{% set abb = r.docs_publics.abb %}{% set edu = r.docs_publics.eduscol %}
{% set m = r.moteur %}
---
numero: "{{ n.numero }}"
type: Note technique
titre: "{{ n.titre }}"
revision: "{{ n.revision }}"
date: "{{ n.date }}"
equipement: "{{ n.equipement }}"
redige: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
verifie: "{{ r.personnes.maintenance.nom }} ({{ r.personnes.maintenance.role }})"
approuve: "{{ r.personnes.qualite.nom }} ({{ r.personnes.qualite.role }})"
diffusion: "{{ r.site.service_maintenance }}, {{ r.site.service_qualite }}, production {{ 'ligne L1' if conv else "banc d'essai" }}"
revisions:
{% for rv in n.revisions %}
  - ["{{ rv[0] }}", "{{ rv[1] }}", "{{ rv[2] }}", "{{ rv[3] }}"]
{% endfor %}
---

# {{ n.titre }}

## 1. Objet et domaine d'application

La présente note définit les règles qui relient les mesures de surveillance (vibration, courant, température) à une cause probable et à une action. Elle s'applique au{{ 'x' if conv }} {{ n.domaine }}.

{% if conv %}
Le banc d'essai BANC-ICAM-01, équipé du même motoréducteur, relève de la note NT-DIAG-01. Les seuils des deux notes diffèrent : les convoyeurs fonctionnent en continu, avec des charges qui varient selon le format des cartons.
{% else %}
Les convoyeurs MR-L1-01 à MR-L1-03 de la ligne L1, équipés du même motoréducteur, relèvent de la note NT-DIAG-02 : leurs seuils diffèrent de ceux du banc.
{% endif %}

Chaque règle porte un identifiant **R-xx** qui ne change pas d'une révision à l'autre. Toute modification d'une condition ou d'un seuil fait l'objet d'une nouvelle révision du document.

Une règle désigne une **cause probable**. La cause n'est confirmée qu'après contrôle sur la machine et enregistrement dans le registre des incidents REG-INC-01 [8].

## 2. Documents de référence

{{ tab("Documents de référence") }}
| Réf. | Document | Fichier |
|---|---|---|
| [1] | {{ w.titre }} | {{ w.fichier }} |
| [2] | {{ ls.titre }} | {{ ls.fichier }} |
| [3] | {{ abb.titre }} | {{ abb.fichier }} |
| [4] | {{ edu.titre }} | {{ edu.fichier }} |
| [5] | ISO 10816-1:1995, *Vibrations mécaniques — Évaluation des vibrations des machines par mesurages sur les parties non tournantes*, partie 1 | Norme non détenue : valeurs de zones reprises au § 5.1 |
| [6] | MAN-BANC-01, Manuel du banc d'essai BANC-ICAM-01 | 23_MANUEL_banc_essai.pdf |
| [7] | MO-BAL-01, Mode opératoire d'équilibrage | 22_PROCEDURE_balourd_banc.pdf |
| [8] | REG-INC-01, Registre des incidents des motoréducteurs DR63 | 21_REGISTRE_incidents_DR63.pdf |
{% if conv %}
| [9] | GCQ-L1-01, Gamme de contrôle qualité de la ligne L1 | 24_GAMME_controle_qualite_L1.pdf |
{% endif %}

Les numéros de page cités sont ceux du fichier PDF.

## 3. Grandeurs surveillées

Les grandeurs sont calculées sur des fenêtres de {{ r.acquisition.fenetre_s }} s avec un recouvrement de {{ r.acquisition.recouvrement_pct }} %. La chaîne d'acquisition est décrite dans MAN-BANC-01 [6].

{{ tab("Grandeurs d'entrée des règles") }}
| Symbole | Grandeur | Unité | Capteur |
|---|---|---|---|
| vib_rad | Vitesse vibratoire efficace radiale (maximum des deux axes radiaux) | mm/s RMS | Accéléromètre MPU6050, vitesse obtenue par intégration |
| vib_ax | Vitesse vibratoire efficace axiale | mm/s RMS | Idem |
| vib_max | Maximum de vib_rad et vib_ax | mm/s RMS | — |
| ratio_1x, ratio_2x | Part de l'énergie vibratoire à 1 et 2 fois la fréquence de rotation de l'arbre considéré | 0 à 1 | Calculée sur le spectre 0 à 50 Hz |
| saut_vib | Hausse de vib_rad entre deux fenêtres consécutives | mm/s | — |
| i_rms | Courant efficace d'une phase | A | Pince DFRobot SEN0287 |
| t_carc | Température de carcasse | °C | Sonde PT100 de contact, 2 fils |
| dt_10min | Pente de t_carc sur 10 min | °C/10 min | — |
| score | Score d'anomalie du modèle de surveillance | 0 à 1 | — |

Les valeurs de référence **ref_vib**, **ref_i** et **ref_t** sont les médianes des enregistrements sains du même régime (à vide ou en charge) et du même produit. On note d_vib = vib_rad − ref_vib, r_i = (i_rms − ref_i) / ref_i et d_t = t_carc − ref_t.

{{ tab("Fréquences caractéristiques du motoréducteur " ~ m.designation) }}
| Arbre | Vitesse (tr/min) | 1X (Hz) | 2X (Hz) |
|---|---|---|---|
| Moteur | {{ m.vitesse_tr_min | fr }} | {{ m.frequence_1x_moteur_hz | fr(1) }} | {{ m.frequence_2x_moteur_hz | fr(1) }} |
| Sortie du réducteur (i = {{ m.rapport_i | fr }}) | {{ m.vitesse_sortie_tr_min | fr }} | {{ m.frequence_1x_sortie_hz | fr(2) }} | {{ (2 * m.frequence_1x_sortie_hz) | fr(2) }} |

## 4. Principes d'application

1. **Ordre d'évaluation.** Règles de validité R-10 et R-11, puis classification R-01 et alerte R-02, puis règles de cause R-03 à R-09, puis R-12.
2. **Confirmation.** Une règle n'est déclarée active qu'après {{ s.confirmation_fenetres }} fenêtres consécutives.
3. **Classe de machine.** Le moteur DR63M4 ({{ m.puissance_kw | fr(2) }} kW) relève de la classe I de l'ISO 10816-1 : petites machines jusqu'à 15 kW [5].
4. **Références.** Toute intervention qui modifie la machine, la charge ou le produit impose un nouvel enregistrement de référence.
5. **Origine des seuils.** Les seuils notés « Norme » sont tirés des documents de référence. Les seuils notés « Réglage site » sont des valeurs de réglage, revues après chaque trimestre d'historique.

**NOTE** — La vitesse vibratoire est obtenue par intégration de l'accélération dans la bande {{ r.acquisition.bande_utile_hz }} Hz [6]. Les limites de l'ISO 10816 supposent une mesure large bande (10 à 1000 Hz) : la comparaison aux zones est indicative.

{{ fig("diag_arbre", "Arbre de décision : du symptôme à la règle de cause") }}

## 5. Seuils vibratoires

### 5.1 R-01 — Zone de sévérité vibratoire (ISO 10816-1, classe I)

R-01 situe le niveau global vib_max. Elle ne désigne pas de cause.

{{ tab("Zones de sévérité vibratoire, classe I") }}
<table>
<tr><th>Zone</th><th>vib_max (mm/s RMS)</th><th>État</th><th>Action</th></tr>
{% for z in r.zones_iso_classe_I %}
<tr><td class="c" style="background:{{ z.couleur }};color:{{ 'white' if z.zone in 'AD' else 'black' }};font-weight:bold">{{ z.zone }}</td><td>{% if z.max %}{{ '< ' if z.min == 0 else (z.min | fr) ~ ' à ' }}{{ z.max | fr }}{% else %}≥ {{ z.min | fr }}{% endif %}</td><td>{{ z.etat }}</td><td>{{ z.action }}</td></tr>
{% endfor %}
<tr><td class="c" style="background:#000;color:white;font-weight:bold">—</td><td>≥ {{ r.arret_immediat_mm_s | fr }}</td><td>Critique</td><td>Arrêt immédiat</td></tr>
</table>

Origine : zones de l'ISO 10816-1 pour la classe I [5] ; seuil d'arrêt immédiat : réglage site, égal à 1,25 fois la limite basse de la zone D.

{{ fig("diag_zones", "Échelle des zones de sévérité vibratoire, classe I", 92) }}

Pour comparaison, la limite de réception à vide d'un moteur découplé de hauteur d'arbre 56 à 132 mm est de 1,6 mm/s RMS en classe de vibration A et de 0,7 mm/s RMS en classe B, selon la CEI 60034-14 [1, p.{{ w.pages.vibrations }}, tableau 7.5]. Elle ne s'applique pas à une machine accouplée à sa charge.

### 5.2 R-02 — Alerte relative

R-02 signale une hausse vibratoire par rapport à la référence du régime.

{{ tab("Conditions de la règle R-02") }}
| Condition | Seuil | Origine |
|---|---|---|
| Régime établi (pas de transitoire) | — | — |
| vib_max ≥ ref_vib + {{ s.alerte_relative_mm_s | fr(2) }} mm/s | Hausse relative | Réglage site |
| ou vib_max ≥ {{ s.alerte_plafond_mm_s | fr(2) }} mm/s | 1,25 fois la limite haute de la zone B | Réglage site, d'après [5] |

Action : ouvrir une alerte, rechercher la règle de cause applicable et consulter le registre REG-INC-01 pour le même équipement [8].

## 6. Règles de cause

{{ fig("diag_spectres", "Spectres types de vitesse vibratoire par défaut (motoréducteur DR63M4, 0 à 50 Hz)") }}

### 6.1 R-03 — Balourd

**Symptômes typiques** : la vibration augmente sur les axes radiaux, le courant et la température restent stables. Le spectre est dominé par la fréquence de rotation de la pièce déséquilibrée : 1X de l'arbre de sortie ({{ m.frequence_1x_sortie_hz | fr(2) }} Hz) pour {{ 'un plateau ou une poulie' if conv else 'le disque d\'essai' }}, 1X du moteur ({{ m.frequence_1x_moteur_hz | fr(1) }} Hz) pour le ventilateur ou le rotor.

{{ tab("Conditions de la règle R-03") }}
| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Vibration principalement radiale | vib_ax / vib_rad < {{ s.r03_ax_rad_max | fr }} | Réglage site, d'après [4, p.{{ edu.pages.avaries }}] |
| Courant stable | \|r_i\| < {{ s.r03_ri_max | pct }} | Réglage site |
| Température stable | dt_10min < {{ s.r03_dt_max | fr }} °C | Réglage site |
| Composante 1X dominante | ratio_1x ≥ {{ s.r03_ratio1x_min | fr }} | Réglage site, d'après [4, p.{{ edu.pages.avaries }}] |

**Cause probable** : balourd des masses tournantes : {{ 'dépôt ou encrassement sur un plateau ou une poulie, pièce remontée avec une clavette entière, ventilateur endommagé' if conv else 'masse d\'essai sur le disque, disque remonté avec une clavette entière, ventilateur endommagé' }}.

**Actions** :

1. En zone D, arrêt contrôlé.
2. Consigner. Contrôler l'état, la propreté et la fixation des masses tournantes.
3. Vérifier que les pièces montées sur l'arbre sont équilibrées avec une demi-clavette [1, p.{{ w.pages.equilibrage }}, § 6.3] [3, p.{{ abb.pages.equilibrage }}].
4. Rééquilibrer selon MO-BAL-01 [7].
5. Critère de remise en service : retour en zone A ou B et critères d'acceptation de MO-BAL-01 [7, § 8.3].

**Références** : « Composants non équilibrés ou machine entraînée non équilibrée → Rééquilibrez le groupe de machines » [1, p.{{ w.pages.depannage }}] ; signature 1 × fréquence de rotation, radiale [4, p.{{ edu.pages.avaries }}] ; surveillance des balourds en maintenance préventive [2, p.{{ ls.pages.maintenance_preventive }}].

### 6.2 R-04 — Désalignement

**Symptômes typiques** : la vibration augmente surtout dans l'axe de l'arbre, souvent après un démontage ou un changement d'accouplement. Raie marquée à 2X du moteur ({{ m.frequence_2x_moteur_hz | fr(0) }} Hz).

{{ tab("Conditions de la règle R-04") }}
| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Vibration axiale élevée | vib_ax / vib_rad ≥ {{ s.r04_ax_rad_min | fr }} | Réglage site, d'après [4, p.{{ edu.pages.avaries }}] |
| ou composante 2X marquée | ratio_2x ≥ {{ s.r04_ratio2x_min | fr }} | Réglage site, d'après [4, p.{{ edu.pages.avaries }}] |

**Cause probable** : désalignement entre le motoréducteur et la machine entraînée, accouplement usé ou mal remonté, base mal nivelée.

**Actions** : arrêter et consigner. Contrôler l'alignement au comparateur ou au laser : l'excentricité sur un tour complet ne doit pas dépasser 0,03 mm [1, p.{{ w.pages.alignement }}, § 6.6] ; voir aussi [2, p.{{ ls.pages.alignement }}] et [3, p.{{ abb.pages.alignement }}].

**Références** : « Désalignement / Base non nivelée → Alignez / nivelez le moteur avec la machine entraînée » [1, p.{{ w.pages.depannage }}] ; 2 × fréquence de rotation, axial et radial [4, p.{{ edu.pages.avaries }}].

### 6.3 R-05 — Roulement dégradé

**Symptômes typiques** : la température monte côté palier et la vibration augmente lentement, sur plusieurs jours, le courant reste stable.

{{ tab("Conditions de la règle R-05") }}
| Condition | Seuil | Origine |
|---|---|---|
| Régime établi depuis au moins 10 min | — | R-11 |
| Échauffement | d_t ≥ {{ s.r05_dt_min | fr }} °C | Réglage site |
| Hausse vibratoire | d_vib ≥ {{ s.r05_dvib_min | fr }} mm/s | Réglage site |
| Courant stable | r_i < {{ s.r05_ri_max | pct }} | Réglage site |

**Cause probable** : roulement fatigué ou graisse dégradée. Roulements du DR63 en motoréducteur : {{ m.roulement_A }} côté A, {{ m.roulement_B }} côté B, {{ m.graisse | lower }} [6]. Un balourd ou un désalignement prolongé accélère la fatigue des roulements.

**Actions** : contrôler le roulement (bruit, jeu, échauffement). Les roulements n'étant pas regraissables, les remplacer. Rechercher un balourd (R-03) ou un désalignement (R-04) à l'origine. Température de palier admissible : alarme à 110 °C et déclenchement à 120 °C [1, p.{{ w.pages.temperatures_paliers }}, tableau 6.5] ; la sonde de carcasse du banc en donne une image atténuée.

**NOTE** — Les fréquences de défaut de roulement sont au-dessus de la bande utile de la chaîne d'acquisition [6]. R-05 ne détecte qu'un défaut avancé.

**Références** : « Paliers endommagés → Remplacez les paliers » [1, p.{{ w.pages.depannage }}] ; paliers et roulements [2, p.{{ ls.pages.paliers }}].

### 6.4 R-06 — Surcharge

**Symptômes typiques** : le courant et la température augmentent ensemble, la vibration reste normale.

{{ tab("Conditions de la règle R-06") }}
| Condition | Seuil | Origine |
|---|---|---|
| En charge, régime établi depuis au moins 10 min | — | R-11 |
| Hausse de courant | r_i ≥ {{ s.r06_ri_min | pct }} | Réglage site |
| Échauffement | d_t ≥ {{ s.r06_dt_min | fr }} °C | Réglage site |
| Vibration normale | d_vib < 0,45 mm/s | Réglage site |

**Cause probable** : couple résistant trop élevé : {{ 'bourrage de cartons, guide mal réglé, frottement de la bande' if conv else 'frein à poudre trop serré, frottement de la charge' }}.

**Actions** : « Mesurez le courant du moteur, évaluez l'application et, si nécessaire, réduisez la charge » [1, p.{{ w.pages.depannage }}]. Comparer au courant nominal de plaque : {{ m.courant_400v_a | fr(2) }} A sous 400 V [6].

{{ fig("diag_surcharge", "Évolution type du courant et de la température lors d'une surcharge progressive") }}

### 6.5 R-07 — Refroidissement insuffisant

**Symptômes typiques** : le moteur chauffe alors que le courant et la vibration restent normaux.

{{ tab("Conditions de la règle R-07") }}
| Condition | Seuil | Origine |
|---|---|---|
| Régime établi depuis au moins 10 min | — | R-11 |
| Échauffement | d_t ≥ {{ s.r07_dt_min | fr }} °C | Réglage site |
| Courant peu modifié | \|r_i\| < {{ s.r07_ri_max | pct }} | Réglage site |
| Vibration normale | d_vib < {{ s.r07_dvib_max | fr }} mm/s | Réglage site |

**Cause probable** : entrée d'air, ailettes ou capot de ventilateur encrassés, ventilateur endommagé, température ambiante élevée.

**Actions** : nettoyer l'entrée et la sortie d'air et les ailettes, vérifier la distance entre le capot de ventilateur et la paroi la plus proche et la température de l'air à l'entrée [1, p.{{ w.pages.depannage }}]. Température ambiante admissible : {{ m.temperature_ambiante }} [1, p.{{ w.pages.vibrations }}].

### 6.6 R-08 — Défaut d'alimentation

**Symptômes typiques** : le courant mesuré est presque nul, ou très élevé, alors que le moteur tourne, ronfle et chauffe.

{{ tab("Conditions de la règle R-08") }}
| Condition | Seuil | Origine |
|---|---|---|
| Régime établi | — | — |
| Courant très élevé | r_i ≥ {{ s.r08_ri_min | pct }} | Réglage site |
| ou courant quasi nul, moteur en rotation | i_rms < {{ s.r08_i_min_a | fr }} A et vib_rad ≥ 0,3 mm/s | Réglage site |

**Cause probable** : mauvais contact, phase manquante, fusible fondu, tension hors tolérance.

**Actions** : arrêter et consigner. Contrôler les fusibles, les raccordements et le serrage de la plaque à bornes ({{ m.couple_plaque_bornes_nm | fr }} N·m sur DR63) [6]. Contrôler la tension du réseau : ± 10 % de la tension nominale au plus [1, p.{{ w.pages.vibrations }}].

**NOTE** — La pince ne mesure qu'une phase : un défaut sur une autre phase peut ne pas être vu [6].

**Références** : « Déséquilibre de tension au niveau des bornes du moteur » [1, p.55] ; guide de dépannage [2, p.{{ ls.pages.depannage }}].

### 6.7 R-09 — Desserrage mécanique

**Symptômes typiques** : la vibration fait un saut brutal d'une mesure à la suivante ; cliquetis. Le spectre montre des harmoniques multiples de la fréquence de rotation.

{{ tab("Conditions de la règle R-09") }}
| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Saut de vibration | saut_vib ≥ {{ s.r09_saut_min | fr }} mm/s | Réglage site |

**Cause probable** : vis de fixation, bride ou support desserrés ; jeu mécanique.

**Actions** : arrêter et consigner. Resserrer aux couples prescrits (bride moteur/réducteur, vis M6 : {{ m.couple_bride_m6_nm }} N·m) [6]. Contrôler le support.

**Références** : « Boulons desserrés → Resserrez les boulons » [1, p.{{ w.pages.depannage }}].

## 7. Règles de validité

### 7.1 R-10 — Données invalides

R-10 est prioritaire sur toutes les autres règles : aucun diagnostic n'est émis.

{{ tab("Conditions de la règle R-10") }}
| Condition (une seule suffit) | Cause probable |
|---|---|
| Écart entre deux enregistrements supérieur à 2 fois la période nominale | Interruption d'acquisition, carte microSD |
| Les trois vitesses vibratoires < 0,02 mm/s alors que i_rms ≥ 0,2 A | Capteur de vibration décollé ou figé |
| Accélération ≥ 98 % de la pleine échelle | Saturation de l'accéléromètre (choc) |
| t_carc < −10 °C ou > 150 °C | Sonde PT100 coupée ou en court-circuit |

**Actions** : appliquer le tableau de dépannage de MAN-BANC-01 [6]. Refaire un enregistrement.

### 7.2 R-11 — Régime transitoire

La sonde PT100 de contact met 8 à 10 min à suivre un changement de régime [6]. Pendant les 10 premières minutes d'un régime :

- la température n'est pas interprétée et les règles R-05, R-06 et R-07 sont suspendues ;
- R-02 et R-12 ne sont pas déclenchées.

### 7.3 R-12 — Anomalie sans cause identifiée

{{ tab("Conditions de la règle R-12") }}
| Condition | Seuil | Origine |
|---|---|---|
| Score d'anomalie élevé | score ≥ {{ s.r12_score_min | fr(2) }} | Réglage site |
| Aucune règle R-03 à R-09 active, pas de régime transitoire | — | — |

**Cause** : non déterminée. Aucune cause n'est proposée.

**Actions** : transmettre au responsable méthodes. Vérifier un changement de produit, de charge ou de référence. Si un balourd faible est suspecté, réaliser un essai selon MO-BAL-01 [7].

## 8. Tableau de synthèse

{{ tab("Matrice symptômes × causes") }}
| Règle | Vibration | Courant | Température | Cause probable |
|---|---|---|---|---|
| R-03 | ↑ radiale, 1X | stable | stable | Balourd |
| R-04 | ↑ axiale ou 2X | stable | stable | Désalignement |
| R-05 | ↑ lente | stable | ↑ | Roulement |
| R-06 | normale | ↑ ≥ {{ s.r06_ri_min | pct }} | ↑ | Surcharge |
| R-07 | normale | stable | ↑ | Refroidissement insuffisant |
| R-08 | présente | ≈ 0 ou ↑ ≥ {{ s.r08_ri_min | pct }} | ↑ possible | Alimentation |
| R-09 | saut brutal | stable | stable | Desserrage |
| R-10 | nulle ou saturée | — | aberrante | Données invalides |
| R-12 | sous seuils | — | — | Non déterminée |

## Annexe A — Conversion des unités vibratoires

Pour une vibration sinusoïdale : valeur efficace (RMS) = valeur crête × 0,707 ; 1 in/s = 25,4 mm/s.

{{ tab("Conversion des unités vibratoires") }}
| in/s crête | mm/s crête | mm/s RMS |
|---|---|---|
| 0,02 | 0,51 | 0,36 |
| 0,026 | 0,66 | 0,47 |
| 0,04 | 1,02 | 0,72 |
| 0,15 | 3,81 | 2,69 |
