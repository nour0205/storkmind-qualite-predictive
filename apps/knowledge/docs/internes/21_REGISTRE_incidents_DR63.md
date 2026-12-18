---
numero: REG-INC-01
type: Registre
titre: Registre des incidents des motoréducteurs DR63
revision: A
date: 16/12/2026
equipement: BANC-ICAM-01, MR-L1-01, MR-L1-02, MR-L1-03
redige: Équipe projet CESI
verifie: —
approuve: —
diffusion: Équipe projet, maintenance, qualité
revisions:
  - [A, 16/12/2026, "Création. Incidents INC-2026-001 à INC-2026-018.", Équipe projet]
---

# Registre des incidents des motoréducteurs DR63

## 1. Objet

Ce registre consigne les incidents détectés par la surveillance des motoréducteurs DR63 : symptômes, valeurs mesurées, règles déclenchées (note NT-DIAG-01), cause retenue, actions et conséquences sur la qualité des lots. Chaque incident porte un identifiant INC-AAAA-NNN qui ne change pas.

## 2. Équipements suivis

| Repère | Désignation | Installation |
|---|---|---|
| BANC-ICAM-01 | Motoréducteur SEW WF20 DR63M4, n° 05.1195625502.0002.07 | Banc d'essai instrumenté (vibration, courant, température) |
| MR-L1-01 | Motoréducteur SEW WF20 DR63M4 | Convoyeur d'entrée, ligne de conditionnement L1 |
| MR-L1-02 | Motoréducteur SEW WF20 DR63M4 | Convoyeur de fermeture des cartons, ligne L1 |
| MR-L1-03 | Motoréducteur SEW WF20 DR63M4 | Convoyeur de sortie, ligne L1 |

## 3. Valeurs de référence d'exploitation

| Régime | Vibration radiale (mm/s RMS) | Courant (A) | Température de carcasse (°C) |
|---|---|---|---|
| À vide | 0,60 | 0,52 | 33 |
| En charge | 0,85 | 0,78 | 41 |

Ces valeurs sont les médianes des enregistrements sains. Elles sont révisées après toute modification de la machine, de la charge ou du produit (voir INC-2026-013).

## 4. Codification

| Champ | Valeurs |
|---|---|
| Statut | **Hypothèse** : cause non vérifiée. **Confirmé** : cause vérifiée sur la machine. **Rejeté** : fausse alerte. |
| Zone | Zone de sévérité vibratoire ISO 10816-1, classe I (règle R-01) : A, B, C, D |
| Règles | Identifiants de la note NT-DIAG-01 |
| Part 1X / 2X | Part de l'énergie vibratoire à 1 ou 2 fois la fréquence de rotation (0 à 1) |

## 5. Synthèse

| Incident | Date | Équipement | Règles | Cause retenue | Statut |
|---|---|---|---|---|---|
| INC-2026-001 | 08/09/2026 | MR-L1-02 | R-02, R-03 | Balourd par encrassement : dépôt de colle sur le plateau d'entraînement | Confirmé |
| INC-2026-002 | 15/09/2026 | BANC-ICAM-01 | R-02, R-03 | Balourd d'essai volontaire (MO-BAL-01, niveau 1) | Confirmé |
| INC-2026-003 | 22/09/2026 | MR-L1-01 | R-02, R-04 | Désalignement moteur / convoyeur après remplacement de l'accouplement | Confirmé |
| INC-2026-004 | 02/10/2026 | MR-L1-03 | R-06 | Surcharge : bourrage partiel du convoyeur (cartons coincés sous le guide) | Confirmé |
| INC-2026-005 | 06/10/2026 | BANC-ICAM-01 | R-10 | Capteur MPU6050 décollé (adhésif double face lâché) | Rejeté |
| INC-2026-006 | 13/10/2026 | MR-L1-02 | R-02, R-03 | Balourd du moteur : pale du ventilateur cassée | Confirmé |
| INC-2026-007 | 20/10/2026 | BANC-ICAM-01 | R-11 | Transitoire thermique normal (latence PT100 de 8 à 10 min) | Rejeté |
| INC-2026-008 | 27/10/2026 | MR-L1-01 | R-05 | Roulement côté A (6303-2Z-C3) avec graisse dégradée, jeu perceptible | Confirmé |
| INC-2026-009 | 03/11/2026 | MR-L1-03 | R-08 | Phase manquante : écrou desserré sur la plaque à bornes | Confirmé |
| INC-2026-010 | 05/11/2026 | BANC-ICAM-01 | R-02, R-03 | Balourd d'essai volontaire (MO-BAL-01, niveau 2) | Confirmé |
| INC-2026-011 | 10/11/2026 | MR-L1-02 | R-02, R-09 | Desserrage : deux vis de la bride moteur/réducteur desserrées | Confirmé |
| INC-2026-012 | 17/11/2026 | BANC-ICAM-01 | R-02, R-03 | Balourd d'essai volontaire (MO-BAL-01, niveau 3), zone D | Confirmé |
| INC-2026-013 | 19/11/2026 | MR-L1-01 | R-12 | Changement de produit (carton plus lourd) : la référence du régime n'était plus valable | Confirmé |
| INC-2026-014 | 24/11/2026 | BANC-ICAM-01 | R-10 | Saturation de l'accéléromètre (±2 g) : outil posé sur le carter pendant l'essai | Rejeté |
| INC-2026-015 | 01/12/2026 | MR-L1-03 | R-02, R-03 | Balourd : poulie remontée avec une clavette entière alors qu'elle était équilibrée avec une demi-clavette | Confirmé |
| INC-2026-016 | 03/12/2026 | MR-L1-02 | R-07 | Refroidissement insuffisant : capot de ventilateur colmaté par de la poussière de carton, aérotherme orienté vers le moteur | Confirmé |
| INC-2026-017 | 07/12/2026 | MR-L1-01 | R-02, R-03, R-05 | Balourd non corrigé (encrassement du plateau) ayant fatigué le roulement côté A | Hypothèse |
| INC-2026-018 | 14/12/2026 | BANC-ICAM-01 | R-12 | Balourd d'essai faible (MO-BAL-01, niveau 0) : vu par le modèle mais sous le seuil des règles | Confirmé |

## 6. Fiches d'incident

### INC-2026-001 — MR-L1-02 — Balourd

| Champ | Valeur |
|---|---|
| Date | 08/09/2026 |
| Équipement | MR-L1-02 |
| Régime | En charge, depuis 120 min |
| Symptômes | Vibration radiale en hausse progressive sur 2 jours, courant et température stables |
| Vibration radiale / axiale | 2,6 / 0,7 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,78 / 0,06 |
| Saut entre deux mesures | 0,1 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 41,5 °C (référence 41), pente 0,2 °C/10 min |
| Score d'anomalie | 0,97 |
| Zone | C |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd par encrassement : dépôt de colle sur le plateau d'entraînement |
| Statut | Confirmé |
| Actions | Nettoyage du plateau, contrôle de la fixation, contrôle vibratoire de retour |
| Durée d'arrêt | 35 min |
| Vibration après intervention | 0,9 mm/s RMS |
| Conséquence qualité | Lot L-2609-08 : 2,1 % de cartons mal fermés, lot mis en contrôle renforcé |

### INC-2026-002 — BANC-ICAM-01 — Balourd

| Champ | Valeur |
|---|---|
| Date | 15/09/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | En charge, depuis 30 min |
| Symptômes | Essai : masse de balourd niveau 1 ajoutée sur le disque d'essai |
| Vibration radiale / axiale | 1,45 / 0,4 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,66 / 0,05 |
| Saut entre deux mesures | 0,05 mm/s |
| Courant | 0,78 A (référence 0,78) |
| Température de carcasse | 41 °C (référence 41), pente 0,1 °C/10 min |
| Score d'anomalie | 0,88 |
| Zone | B |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd d'essai volontaire (MO-BAL-01, niveau 1) |
| Statut | Confirmé |
| Actions | Retrait de la masse d'essai, retour à la référence |
| Durée d'arrêt | 10 min |
| Vibration après intervention | 0,84 mm/s RMS |
| Conséquence qualité | Aucun (essai) |

### INC-2026-003 — MR-L1-01 — Désalignement

| Champ | Valeur |
|---|---|
| Date | 22/09/2026 |
| Équipement | MR-L1-01 |
| Régime | En charge, depuis 90 min |
| Symptômes | Vibration en hausse surtout en axial après remplacement de l'accouplement |
| Vibration radiale / axiale | 1,5 / 1,1 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,35 / 0,42 |
| Saut entre deux mesures | 0,1 mm/s |
| Courant | 0,8 A (référence 0,78) |
| Température de carcasse | 42 °C (référence 41), pente 0,3 °C/10 min |
| Score d'anomalie | 0,93 |
| Zone | B |
| Règles déclenchées | R-02, R-04 |
| Cause retenue | Désalignement moteur / convoyeur après remplacement de l'accouplement |
| Statut | Confirmé |
| Actions | Réalignement au comparateur (excentricité ramenée à 0,02 mm), resserrage du support |
| Durée d'arrêt | 80 min |
| Vibration après intervention | 0,88 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-004 — MR-L1-03 — Surcharge

| Champ | Valeur |
|---|---|
| Date | 02/10/2026 |
| Équipement | MR-L1-03 |
| Régime | En charge, depuis 45 min |
| Symptômes | Courant +22 % et température +11 °C, vibration normale |
| Vibration radiale / axiale | 0,95 / 0,35 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,5 / 0,1 |
| Saut entre deux mesures | 0 mm/s |
| Courant | 0,95 A (référence 0,78) |
| Température de carcasse | 52 °C (référence 41), pente 1,2 °C/10 min |
| Score d'anomalie | 0,9 |
| Zone | B |
| Règles déclenchées | R-06 |
| Cause retenue | Surcharge : bourrage partiel du convoyeur (cartons coincés sous le guide) |
| Statut | Confirmé |
| Actions | Dégagement du bourrage, réglage du guide latéral, contrôle du courant |
| Durée d'arrêt | 25 min |
| Vibration après intervention | 0,86 mm/s RMS |
| Conséquence qualité | Lot L-2610-02 : 14 cartons écrasés, rebutés |

### INC-2026-005 — BANC-ICAM-01 — Données invalides

| Champ | Valeur |
|---|---|
| Date | 06/10/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | En charge, depuis 60 min |
| Symptômes | Les trois vitesses vibratoires tombent à 0,01 mm/s alors que le moteur tourne |
| Vibration radiale / axiale | 0,01 / 0,01 mm/s RMS (référence 0,85) |
| Part 1X / 2X | — / — |
| Saut entre deux mesures | 0 mm/s |
| Courant | 0,77 A (référence 0,78) |
| Température de carcasse | 41 °C (référence 41), pente 0,1 °C/10 min |
| Score d'anomalie | 0,99 |
| Zone | Non calculée (données invalides) |
| Règles déclenchées | R-10 |
| Cause retenue | Capteur MPU6050 décollé (adhésif double face lâché) |
| Statut | Rejeté |
| Actions | Pas de diagnostic. Recollage du capteur à la colle cyanoacrylate, nouvelle session de référence |
| Durée d'arrêt | 15 min |
| Vibration après intervention | 0,86 mm/s RMS |
| Conséquence qualité | Aucun (fausse alerte du modèle) |

### INC-2026-006 — MR-L1-02 — Balourd

| Champ | Valeur |
|---|---|
| Date | 13/10/2026 |
| Équipement | MR-L1-02 |
| Régime | En charge, depuis 200 min |
| Symptômes | Vibration radiale élevée, bruit de souffle irrégulier côté ventilateur |
| Vibration radiale / axiale | 2,1 / 0,55 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,71 / 0,08 |
| Saut entre deux mesures | 0,15 mm/s |
| Courant | 0,8 A (référence 0,78) |
| Température de carcasse | 42,5 °C (référence 41), pente 0,4 °C/10 min |
| Score d'anomalie | 0,95 |
| Zone | C |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd du moteur : pale du ventilateur cassée |
| Statut | Confirmé |
| Actions | Remplacement du ventilateur et du capot, contrôle vibratoire |
| Durée d'arrêt | 60 min |
| Vibration après intervention | 0,82 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-007 — BANC-ICAM-01 — Régime transitoire

| Champ | Valeur |
|---|---|
| Date | 20/10/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | Transitoire, depuis 4 min |
| Symptômes | Score d'anomalie élevé juste après le démarrage, température basse et en hausse rapide |
| Vibration radiale / axiale | 0,88 / 0,3 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,6 / 0,05 |
| Saut entre deux mesures | 0 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 29 °C (référence 41), pente 3,5 °C/10 min |
| Score d'anomalie | 0,85 |
| Zone | B |
| Règles déclenchées | R-11 |
| Cause retenue | Transitoire thermique normal (latence PT100 de 8 à 10 min) |
| Statut | Rejeté |
| Actions | Aucune. Ne pas interpréter la température avant 10 min de régime établi |
| Durée d'arrêt | 0 min |
| Vibration après intervention | 0,88 mm/s RMS |
| Conséquence qualité | Aucun (fausse alerte du modèle) |

### INC-2026-008 — MR-L1-01 — Roulement

| Champ | Valeur |
|---|---|
| Date | 27/10/2026 |
| Équipement | MR-L1-01 |
| Régime | En charge, depuis 300 min |
| Symptômes | Température +9 °C et vibration en lente hausse depuis 3 semaines, courant stable |
| Vibration radiale / axiale | 1,22 / 0,45 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,4 / 0,12 |
| Saut entre deux mesures | 0,02 mm/s |
| Courant | 0,81 A (référence 0,78) |
| Température de carcasse | 50 °C (référence 41), pente 0,6 °C/10 min |
| Score d'anomalie | 0,92 |
| Zone | B |
| Règles déclenchées | R-05 |
| Cause retenue | Roulement côté A (6303-2Z-C3) avec graisse dégradée, jeu perceptible |
| Statut | Confirmé |
| Actions | Remplacement des deux roulements (non regraissables), contrôle de l'alignement |
| Durée d'arrêt | 180 min |
| Vibration après intervention | 0,8 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-009 — MR-L1-03 — Défaut d'alimentation

| Champ | Valeur |
|---|---|
| Date | 03/11/2026 |
| Équipement | MR-L1-03 |
| Régime | En charge, depuis 25 min |
| Symptômes | Courant mesuré quasi nul alors que le moteur tourne, ronflement, échauffement |
| Vibration radiale / axiale | 0,95 / 0,4 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,45 / 0,15 |
| Saut entre deux mesures | 0,05 mm/s |
| Courant | 0,02 A (référence 0,78) |
| Température de carcasse | 47 °C (référence 41), pente 1,5 °C/10 min |
| Score d'anomalie | 0,95 |
| Zone | B |
| Règles déclenchées | R-08 |
| Cause retenue | Phase manquante : écrou desserré sur la plaque à bornes |
| Statut | Confirmé |
| Actions | Consignation, resserrage à 1,6 N·m, contrôle des trois phases et des fusibles |
| Durée d'arrêt | 40 min |
| Vibration après intervention | 0,85 mm/s RMS |
| Conséquence qualité | Lot L-2611-03 : cadence réduite de 30 % pendant 20 min |

### INC-2026-010 — BANC-ICAM-01 — Balourd

| Champ | Valeur |
|---|---|
| Date | 05/11/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | En charge, depuis 30 min |
| Symptômes | Essai : masse de balourd niveau 2 |
| Vibration radiale / axiale | 2,4 / 0,6 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,74 / 0,05 |
| Saut entre deux mesures | 0,08 mm/s |
| Courant | 0,785 A (référence 0,78) |
| Température de carcasse | 41,2 °C (référence 41), pente 0,1 °C/10 min |
| Score d'anomalie | 0,96 |
| Zone | C |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd d'essai volontaire (MO-BAL-01, niveau 2) |
| Statut | Confirmé |
| Actions | Retrait de la masse d'essai |
| Durée d'arrêt | 10 min |
| Vibration après intervention | 0,86 mm/s RMS |
| Conséquence qualité | Aucun (essai) |

### INC-2026-011 — MR-L1-02 — Desserrage

| Champ | Valeur |
|---|---|
| Date | 10/11/2026 |
| Équipement | MR-L1-02 |
| Régime | En charge, depuis 400 min |
| Symptômes | Saut brutal de vibration de 0,8 à 1,9 mm/s entre deux fenêtres |
| Vibration radiale / axiale | 1,9 / 0,7 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,3 / 0,15 |
| Saut entre deux mesures | 1,1 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 41,5 °C (référence 41), pente 0,2 °C/10 min |
| Score d'anomalie | 0,96 |
| Zone | C |
| Règles déclenchées | R-02, R-09 |
| Cause retenue | Desserrage : deux vis de la bride moteur/réducteur desserrées |
| Statut | Confirmé |
| Actions | Consignation, resserrage au couple (M6 : 12 N·m), frein-filet |
| Durée d'arrêt | 30 min |
| Vibration après intervention | 0,87 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-012 — BANC-ICAM-01 — Balourd

| Champ | Valeur |
|---|---|
| Date | 17/11/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | En charge, depuis 20 min |
| Symptômes | Essai : masse de balourd niveau 3, vibration très élevée |
| Vibration radiale / axiale | 4,9 / 1,2 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,81 / 0,05 |
| Saut entre deux mesures | 0,2 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 41,3 °C (référence 41), pente 0,2 °C/10 min |
| Score d'anomalie | 0,99 |
| Zone | D |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd d'essai volontaire (MO-BAL-01, niveau 3), zone D |
| Statut | Confirmé |
| Actions | Arrêt immédiat, retrait de la masse, niveau 3 retiré du plan d'essai |
| Durée d'arrêt | 15 min |
| Vibration après intervention | 0,85 mm/s RMS |
| Conséquence qualité | Aucun (essai) |

### INC-2026-013 — MR-L1-01 — Anomalie sans cause identifiée

| Champ | Valeur |
|---|---|
| Date | 19/11/2026 |
| Équipement | MR-L1-01 |
| Régime | En charge, depuis 600 min |
| Symptômes | Score d'anomalie élevé, aucune grandeur hors seuil |
| Vibration radiale / axiale | 1,0 / 0,4 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,45 / 0,1 |
| Saut entre deux mesures | 0,02 mm/s |
| Courant | 0,8 A (référence 0,78) |
| Température de carcasse | 42 °C (référence 41), pente 0,1 °C/10 min |
| Score d'anomalie | 0,91 |
| Zone | B |
| Règles déclenchées | R-12 |
| Cause retenue | Changement de produit (carton plus lourd) : la référence du régime n'était plus valable |
| Statut | Confirmé |
| Actions | Nouvelle session de référence pour le produit, mise à jour de ref_vib, ref_i, ref_t |
| Durée d'arrêt | 0 min |
| Vibration après intervention | 1,0 mm/s RMS |
| Conséquence qualité | Aucun |

### INC-2026-014 — BANC-ICAM-01 — Données invalides

| Champ | Valeur |
|---|---|
| Date | 24/11/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | En charge, depuis 50 min |
| Symptômes | Pic isolé d'accélération à la pleine échelle |
| Vibration radiale / axiale | 1,1 / 0,5 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,5 / 0,1 |
| Saut entre deux mesures | 0,3 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 41 °C (référence 41), pente 0,1 °C/10 min |
| Score d'anomalie | 0,94 |
| Zone | Non calculée (données invalides) |
| Règles déclenchées | R-10 |
| Cause retenue | Saturation de l'accéléromètre (±2 g) : outil posé sur le carter pendant l'essai |
| Statut | Rejeté |
| Actions | Pas de diagnostic. Consigne de ne rien poser sur le banc, étudier la plage ±4 g |
| Durée d'arrêt | 0 min |
| Vibration après intervention | 0,85 mm/s RMS |
| Conséquence qualité | Aucun (fausse alerte) |

### INC-2026-015 — MR-L1-03 — Balourd

| Champ | Valeur |
|---|---|
| Date | 01/12/2026 |
| Équipement | MR-L1-03 |
| Régime | En charge, depuis 90 min |
| Symptômes | Vibration radiale élevée dès la remise en service après maintenance de la poulie |
| Vibration radiale / axiale | 2,0 / 0,5 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,72 / 0,07 |
| Saut entre deux mesures | 0,05 mm/s |
| Courant | 0,79 A (référence 0,78) |
| Température de carcasse | 41,8 °C (référence 41), pente 0,3 °C/10 min |
| Score d'anomalie | 0,96 |
| Zone | C |
| Règles déclenchées | R-02, R-03 |
| Cause retenue | Balourd : poulie remontée avec une clavette entière alors qu'elle était équilibrée avec une demi-clavette |
| Statut | Confirmé |
| Actions | Remplacement par une demi-clavette, rééquilibrage, mise à jour de la gamme de maintenance |
| Durée d'arrêt | 45 min |
| Vibration après intervention | 0,88 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-016 — MR-L1-02 — Refroidissement insuffisant

| Champ | Valeur |
|---|---|
| Date | 03/12/2026 |
| Équipement | MR-L1-02 |
| Régime | En charge, depuis 240 min |
| Symptômes | Température +17 °C, courant et vibration quasi normaux |
| Vibration radiale / axiale | 0,92 / 0,35 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,5 / 0,1 |
| Saut entre deux mesures | 0,02 mm/s |
| Courant | 0,84 A (référence 0,78) |
| Température de carcasse | 58 °C (référence 41), pente 0,8 °C/10 min |
| Score d'anomalie | 0,93 |
| Zone | B |
| Règles déclenchées | R-07 |
| Cause retenue | Refroidissement insuffisant : capot de ventilateur colmaté par de la poussière de carton, aérotherme orienté vers le moteur |
| Statut | Confirmé |
| Actions | Nettoyage du capot et des ailettes, réorientation de l'aérotherme |
| Durée d'arrêt | 20 min |
| Vibration après intervention | 0,9 mm/s RMS |
| Conséquence qualité | Aucun constaté |

### INC-2026-017 — MR-L1-01 — Balourd + Roulement

| Champ | Valeur |
|---|---|
| Date | 07/12/2026 |
| Équipement | MR-L1-01 |
| Régime | En charge, depuis 500 min |
| Symptômes | Vibration radiale élevée depuis 10 jours, puis température en hausse |
| Vibration radiale / axiale | 2,3 / 0,6 mm/s RMS (référence 0,85) |
| Part 1X / 2X | 0,62 / 0,08 |
| Saut entre deux mesures | 0,05 mm/s |
| Courant | 0,81 A (référence 0,78) |
| Température de carcasse | 50 °C (référence 41), pente 0,5 °C/10 min |
| Score d'anomalie | 0,98 |
| Zone | C |
| Règles déclenchées | R-02, R-03, R-05 |
| Cause retenue | Balourd non corrigé (encrassement du plateau) ayant fatigué le roulement côté A |
| Statut | Hypothèse |
| Actions | Nettoyage et rééquilibrage faits, remplacement du roulement planifié au prochain arrêt |
| Durée d'arrêt | 30 min |
| Vibration après intervention | 1,3 mm/s RMS |
| Conséquence qualité | Lot L-2612-07 en contrôle renforcé |

### INC-2026-018 — BANC-ICAM-01 — Anomalie sans cause identifiée

| Champ | Valeur |
|---|---|
| Date | 14/12/2026 |
| Équipement | BANC-ICAM-01 |
| Régime | À vide, depuis 40 min |
| Symptômes | Score d'anomalie élevé à vide, vibration sous le seuil d'alerte |
| Vibration radiale / axiale | 0,95 / 0,3 mm/s RMS (référence 0,6) |
| Part 1X / 2X | 0,64 / 0,05 |
| Saut entre deux mesures | 0,03 mm/s |
| Courant | 0,52 A (référence 0,52) |
| Température de carcasse | 33,2 °C (référence 33), pente 0,1 °C/10 min |
| Score d'anomalie | 0,86 |
| Zone | B |
| Règles déclenchées | R-12 |
| Cause retenue | Balourd d'essai faible (MO-BAL-01, niveau 0) : vu par le modèle mais sous le seuil des règles |
| Statut | Confirmé |
| Actions | Retrait de la masse. Seuil relatif à revoir sur données réelles |
| Durée d'arrêt | 10 min |
| Vibration après intervention | 0,61 mm/s RMS |
| Conséquence qualité | Aucun (essai) |
