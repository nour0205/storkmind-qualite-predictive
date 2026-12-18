{% set m = r.moteur %}{% set a = r.acquisition %}
{% set w = r.docs_publics.weg %}{% set ls = r.docs_publics.leroy %}
---
numero: MAN-BANC-01
type: Manuel
titre: "Manuel du banc d'essai BANC-ICAM-01"
revision: "A"
date: "10/11/2026"
equipement: "Banc BANC-ICAM-01 — motoréducteur SEW WF20 DR63M4, n° {{ m.numero_serie_banc }}"
redige: "{{ r.personnes.technicien_banc.nom }} ({{ r.personnes.technicien_banc.role }})"
verifie: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
approuve: "{{ r.personnes.maintenance.nom }} ({{ r.personnes.maintenance.role }})"
diffusion: "{{ r.site.service_maintenance }}, opérateurs du banc d'essai"
revisions:
  - ["A", "10/11/2026", "Création.", "{{ r.personnes.technicien_banc.nom }}"]
---

# Manuel du banc d'essai BANC-ICAM-01

## 1. Présentation

Le banc BANC-ICAM-01 reproduit, à l'atelier, l'entraînement des convoyeurs de la ligne L1 : il porte le même motoréducteur {{ m.constructeur }} {{ m.designation }}. Il sert à enregistrer des données saines et des données de défaut étiquetées (balourd d'essai, surcharge au frein à poudre), et à valider les règles de diagnostic NT-DIAG-01 avant leur transposition aux convoyeurs.

{{ fig("banc_synoptique", "Synoptique de la chaîne de mesure, du capteur aux règles de diagnostic") }}

## 2. Caractéristiques du motoréducteur

{{ tab("Caractéristiques du motoréducteur (plaque signalétique)") }}
| Caractéristique | Valeur |
|---|---|
| Désignation | {{ m.constructeur }} {{ m.designation }} |
| Réducteur | {{ m.type_reducteur }} |
| Moteur | {{ m.type_moteur }} |
| N° de série | {{ m.numero_serie_banc }} (année {{ m.annee }}) |
| Puissance nominale | {{ m.puissance_kw | fr(2) }} kW, service {{ m.service }} |
| Tension, fréquence | {{ m.tension }}, {{ m.frequence_hz }} Hz |
| Courant nominal | {{ m.courant_400v_a | fr(2) }} A sous 400 V ; {{ m.courant_230v_a | fr(2) }} A sous 230 V |
| Vitesse nominale moteur | {{ m.vitesse_tr_min | fr }} tr/min |
| Facteur de puissance, rendement | cos φ = {{ m.cos_phi | fr(2) }} ; η = {{ m.rendement_pct }} % |
| Rapport de réduction i | {{ m.rapport_i | fr }} |
| Vitesse et couple de sortie | {{ m.vitesse_sortie_tr_min }} tr/min ; {{ m.couple_sortie_nm | fr(1) }} N·m |
| Protection, isolation | {{ m.indice_protection }}, classe {{ m.classe_isolation }} |
| Masse | {{ m.masse_kg | fr(1) }} kg |
| Roulements | {{ m.roulement_A }} côté A ; {{ m.roulement_B }} côté B ; {{ m.graisse | lower }} |
| Couples de serrage | Plaque à bornes : {{ m.couple_plaque_bornes_nm | fr }} N·m ; bride moteur/réducteur (4 vis M6) : {{ m.couple_bride_m6_nm }} N·m |
| Température ambiante admissible | {{ m.temperature_ambiante }} |

{{ fig("banc_eclate", "Vue éclatée simplifiée du motoréducteur et de la charge (repères du tableau 2)") }}

{{ tab("Nomenclature de la vue éclatée") }}
| Repère | Pièce |
|---|---|
{% for e in r.eclate %}
| {{ e.rep }} | {{ e.piece }} |
{% endfor %}

## 3. Chaîne d'acquisition

{{ tab("Capteurs du banc") }}
| Repère | Grandeur | Modèle | Liaison | Plage | Résolution | Cadence |
|---|---|---|---|---|---|---|
{% for c in r.capteurs %}
| {{ c.repere }} | {{ c.grandeur }} | {{ c.modele }} | {{ c.liaison }} | {{ c.plage }} | {{ c.resolution }} | {{ c.cadence }} |
{% endfor %}

Fixation des capteurs :

{% for c in r.capteurs %}
- **{{ c.repere }}** : {{ c.fixation }}.
{% endfor %}

L'accéléromètre est lu à {{ a.cadence_vibration_hz }} éch./s avec un filtre passe-bas numérique (DLPF) à {{ a.filtre_dlpf_hz }} Hz. La vitesse vibratoire est obtenue par intégration de l'accélération ; la **bande utile est de {{ a.bande_utile_hz }} Hz**. Les fréquences de défaut de roulement, au-delà de 100 Hz, ne sont pas observables.

La sonde PT100 étant posée sur la carcasse, elle suit les changements de régime avec un retard de **8 à 10 minutes**. La pince ne mesure qu'une phase (L1).

{{ fig("banc_implantation", "Implantation des capteurs sur le banc") }}

## 4. Câblage

{{ tab("Affectation des broches de l'Arduino Mega 2560") }}
| Broche | Signal | Module |
|---|---|---|
{% for b in a.broches %}
| {{ b.broche }} | {{ b.signal }} | {{ b.capteur }} |
{% endfor %}

{{ fig("banc_cablage", "Schéma de câblage de l'Arduino Mega et des modules") }}

**ATTENTION** — La pince SEN0287 s'installe sur un seul conducteur de phase, dans l'armoire, moteur consigné. La mise en place sur un câble multiconducteur donne une mesure nulle.

## 5. Mise en service d'une session

1. Vérifier le collage du capteur S1 et le serrage du collier de S2.
2. Insérer une carte microSD formatée (FAT32) ; l'Arduino crée un fichier par session.
3. Mettre l'Arduino sous tension : il annonce sur la liaison série le numéro de session et les capteurs détectés (MPU6050 à l'adresse 0x68, MAX31865 sans défaut).
4. Saisir le régime (a_vide ou en_charge) ; démarrer le moteur ; attendre 10 min avant toute exploitation de la température.
5. Marquer tout événement (pose d'une masse, réglage du frein) avec le bouton D7.

{{ fig("banc_acquisition", "Exemple d'enregistrement d'une session complète : démarrage à froid, trois paliers de charge, arrêt") }}

## 6. Format des données

Une ligne par fenêtre de {{ a.fenetre_s }} s (recouvrement {{ a.recouvrement_pct }} %), au format CSV séparé par des points-virgules sur la carte, et en JSON sur la liaison série ({{ a.liaison_pc }}).

{{ tab("Colonnes du fichier d'acquisition") }}
| Colonne | Unité | Description |
|---|---|---|
{% for c in a.colonnes_csv %}
| {{ c.nom }} | {{ c.unite }} | {{ c.description }} |
{% endfor %}

## 7. Maintenance de premier niveau

{{ tab("Plan de maintenance de premier niveau") }}
| Opération | Fréquence | Durée (min) | Intervenant |
|---|---|---|---|
{% for o in r.maintenance_niveau1 %}
| {{ o.operation }} | {{ o.frequence }} | {{ o.duree_min }} | {{ o.intervenant }} |
{% endfor %}

Les roulements fermés ne se regraissent pas : en cas de bruit ou d'échauffement, ils se remplacent par paire. Résistance d'isolement : voir [{{ w.fichier }}, p.{{ w.pages.isolement }}] et [{{ ls.fichier }}, p.{{ ls.pages.isolement }}].

## 8. Dépannage de la chaîne de mesure

{{ tab("Dépannage : symptôme, vérification, règle concernée") }}
| Symptôme | Vérification | Règle |
|---|---|---|
{% for d in r.depannage %}
| {{ d.symptome }} | {{ d.verification }} | {{ d.renvoi }} |
{% endfor %}
