---
numero: NT-DIAG-01
type: Note technique
titre: Règles de diagnostic des motoréducteurs DR63 — surveillance vibration, courant et température
revision: A
date: 16/12/2026
equipement: Motoréducteurs SEW WF20 DR63M4 (banc BANC-ICAM-01, convoyeurs MR-L1-01 à MR-L1-03)
redige: Équipe projet CESI
verifie: —
approuve: —
diffusion: Équipe projet, maintenance, qualité
revisions:
  - [A, 16/12/2026, Création. Règles R-01 à R-12., Équipe projet]
---

# Règles de diagnostic des motoréducteurs DR63

## 1. Objet et domaine d'application

La présente note définit les règles qui relient les mesures de surveillance (vibration, courant, température) à une cause probable et à une action. Elle s'applique aux motoréducteurs SEW-EURODRIVE WF20 DR63M4 du banc BANC-ICAM-01 et des convoyeurs MR-L1-01 à MR-L1-03.

Chaque règle porte un identifiant **R-xx** qui ne change pas d'une révision à l'autre. Toute modification d'une condition ou d'un seuil fait l'objet d'une nouvelle révision du document.

Une règle désigne une **cause probable**. La cause n'est confirmée qu'après contrôle sur la machine et enregistrement dans le registre des incidents REG-INC-01.

## 2. Documents de référence

| Réf. | Document | Fichier |
|---|---|---|
| [1] | WEG, *Electric Motors — Installation, Operation and Maintenance Manual*, doc. 50033244, rév. 43 (2026) | 01_WEG_moteurs_IOM_50033244_EN_p1-79.pdf |
| [2] | NASA, *Reliability-Centered Maintenance Guide for Facilities and Collateral Equipment* (2008) | 02_NASA_RCM_Guide_2008.pdf |
| [3] | U.S. DOE / FEMP, *O&M Best Practices Guide*, ch. 6 « Predictive Maintenance Technologies » (2010) | 03_DOE_FEMP_OM_Guide_Ch6_Predictive.pdf |
| [4] | U.S. DOE, *Improving Motor and Drive System Performance: A Sourcebook for Industry* (2008) | 04_DOE_Motor_Sourcebook_2008.pdf |
| [5] | Calderon-Uribe et al., *Unbalance Detection in Induction Motors through Vibration Signals*, Applied Sciences 13 (2023) | 06_MDPI_Unbalance_IM_2023.pdf |
| [6] | Analog Devices, *MAX31865 RTD-to-Digital Converter*, datasheet rév. 3 | 08_MAX31865_datasheet.pdf |
| [7] | Fiche moteur du banc — SEW WF20 DR63M4 | 10_FICHE_moteur_banc_ICAM_SEW_WF20_DR63M4.md |
| [8] | Fiche capteurs et chaîne d'acquisition du banc | 11_FICHE_capteurs_chaine_acquisition_banc_ICAM.md |
| [9] | MO-BAL-01, Création et correction d'un balourd sur le banc | 22_PROCEDURE_balourd_banc.pdf |
| [10] | REG-INC-01, Registre des incidents des motoréducteurs DR63 | 21_REGISTRE_incidents_DR63.pdf |

Les numéros de page cités sont ceux du fichier PDF.

## 3. Grandeurs surveillées

Les grandeurs sont calculées sur des fenêtres de 10 s avec un recouvrement de 50 %.

| Symbole | Grandeur | Unité | Capteur |
|---|---|---|---|
| vib_rad | Vitesse vibratoire efficace radiale (maximum des deux axes radiaux) | mm/s RMS | Accéléromètre MPU6050, vitesse obtenue par intégration |
| vib_ax | Vitesse vibratoire efficace axiale | mm/s RMS | Idem |
| vib_max | Maximum de vib_rad et vib_ax | mm/s RMS | — |
| ratio_1x, ratio_2x | Part de l'énergie vibratoire à 1 et 2 fois la fréquence de rotation | 0 à 1 | Calculée si la cadence d'acquisition dépasse 200 éch./s |
| saut_vib | Hausse de vib_rad entre deux fenêtres consécutives | mm/s | — |
| i_rms | Courant efficace d'une phase | A | Pince DFRobot SEN0287 |
| t_carc | Température de carcasse | °C | Sonde PT100 de contact, 2 fils |
| dt_10min | Pente de t_carc sur 10 min | °C/10 min | — |
| score | Score d'anomalie du modèle de surveillance | 0 à 1 | — |

Les valeurs de référence **ref_vib**, **ref_i** et **ref_t** sont les médianes des enregistrements sains du même régime (à vide ou en charge) et du même produit. On note d_vib = vib_rad − ref_vib, r_i = (i_rms − ref_i) / ref_i et d_t = t_carc − ref_t.

## 4. Principes d'application

1. **Ordre d'évaluation.** Règles de validité R-10 et R-11, puis classification R-01 et alerte R-02, puis règles de cause R-03 à R-09, puis R-12.
2. **Confirmation.** Une règle n'est déclarée active qu'après deux fenêtres consécutives.
3. **Classe de machine.** Les moteurs DR63 sont de très faible puissance : la classe I de l'ISO 10816-1 (petites machines jusqu'à 15 kW) s'applique [2, p.162, tableau 10-7].
4. **Références.** Toute intervention qui modifie la machine, la charge ou le produit impose un nouvel enregistrement de référence.
5. **Origine des seuils.** Les seuils notés « Norme » sont tirés des documents de référence. Les seuils notés « Réglage site » sont des valeurs de réglage initiales, à revoir après trois mois d'historique.

**NOTE** — La vitesse vibratoire est obtenue par intégration de l'accélération. Les limites de l'ISO 10816 supposent une mesure large bande (10 à 1000 Hz) sur les paliers : la comparaison est indicative tant que la bande réelle de la chaîne d'acquisition n'est pas qualifiée [8, § 2].

## 5. Seuils vibratoires

### 5.1 R-01 — Zone de sévérité vibratoire (ISO 10816-1, classe I)

R-01 situe le niveau global vib_max. Elle ne désigne pas de cause.

| Zone | vib_max (mm/s RMS) | État | Action |
|---|---|---|---|
| A | < 0,71 | Bon | Aucune |
| B | 0,71 à 1,8 | Satisfaisant | Fonctionnement sans restriction |
| C | 1,8 à 4,5 | Insatisfaisant | Fonctionnement limité. Planifier une intervention et rechercher la cause (R-03 à R-09) |
| D | ≥ 4,5 | Inacceptable | Arrêt contrôlé et recherche de cause |
| — | ≥ 5,6 | Critique | Arrêt immédiat |

Références : zones ISO 10816-1 [2, p.161, tableau 10-5] ; états A à D [2, p.162, tableau 10-6] ; seuil d'arrêt égal à 1,25 fois la limite haute de la zone C [1, p.60, § 7.2.2].

Valeur de réception à vide d'un moteur de hauteur d'axe 56 à 132 mm, découplé : 2,8 mm/s RMS en grade A et 1,1 mm/s RMS en grade B selon l'IEC 60034-14 [1, p.60, tableau 7.5].

### 5.2 R-02 — Alerte relative

R-02 signale une hausse vibratoire par rapport à la référence du régime.

| Condition | Seuil | Origine |
|---|---|---|
| Régime établi (pas de transitoire) | — | — |
| vib_max ≥ ref_vib + 0,45 mm/s | 25 % de la limite haute de la zone B (1,8 mm/s) | Norme [1, p.60] |
| ou vib_max ≥ 2,25 mm/s | 1,25 fois la limite haute de la zone B | Norme [1, p.60] |

Action : ouvrir une alerte, rechercher la règle de cause applicable et consulter le registre REG-INC-01 pour le même équipement.

## 6. Règles de cause

### 6.1 R-03 — Balourd

**Symptômes typiques** : la vibration augmente sur les axes radiaux, le courant et la température restent stables.

| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Vibration principalement radiale | vib_ax / vib_rad < 0,5 | Réglage site |
| Courant stable | \|r_i\| < 5 % | Réglage site |
| Température stable | dt_10min < 2 °C | Réglage site |
| Composante 1X dominante (si disponible) | ratio_1x ≥ 0,6 | Réglage site, d'après [2, p.158] |

**Cause probable** : balourd des masses tournantes : dépôt ou encrassement sur un plateau ou une poulie, ventilateur endommagé, pièce remontée avec une clavette entière, masse ajoutée.

**Actions** :

1. En zone D, arrêt contrôlé.
2. Consigner. Contrôler l'état, la propreté et la fixation des masses tournantes (plateau, poulie, ventilateur).
3. Vérifier que les pièces montées sur l'arbre sont équilibrées et montées avec une demi-clavette [1, p.35, § 6.3] [7, § 5].
4. Rééquilibrer selon MO-BAL-01 [9].
5. Critère de remise en service : retour en zone A ou B et amplitude à 1X ≤ 0,66 mm/s crête, soit 0,026 in/s crête [2, p.159, tableau 10-1, ligne 1200 tr/min].

**Références** : 1X caractéristique du balourd [2, p.158, § 10.1.7.3] ; limite à 1X en bande étroite [2, p.159] ; « Unbalanced components → Balance the machine set again » [1, p.79] ; défauts détectables par analyse vibratoire [3, p.27, § 6.5.3] ; définition U = m × r [5, p.3, § 2.1] ; défauts d'équilibrage selon SEW [7, § 6].

### 6.2 R-04 — Désalignement

**Symptômes typiques** : la vibration augmente surtout dans l'axe de l'arbre, souvent après un démontage ou un changement d'accouplement.

| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Vibration axiale élevée | vib_ax / vib_rad ≥ 0,5 | Réglage site |
| ou composante 2X marquée | ratio_2x ≥ 0,3 | Réglage site, d'après [2, p.158] |

**Cause probable** : désalignement entre le moteur et la machine entraînée, accouplement usé ou mal remonté, base mal nivelée.

**Actions** : arrêter et consigner. Contrôler l'alignement axial et radial au comparateur ou au laser. Au comparateur, l'excentricité sur un tour complet ne doit pas dépasser 0,03 mm [1, p.37, § 6.6]. Tolérances par vitesse : [2, p.60, tableau 5-3].

**Références** : 2X caractéristique du désalignement [2, p.158] ; vibrations radiales et axiales dues au désalignement [4, p.79].

### 6.3 R-05 — Roulement dégradé ou mal lubrifié

**Symptômes typiques** : la température monte côté palier et la vibration augmente lentement, le courant reste stable.

| Condition | Seuil | Origine |
|---|---|---|
| Régime établi depuis au moins 10 min | — | [8, § 4] |
| Échauffement | d_t ≥ 8 °C | Réglage site |
| Hausse vibratoire | d_vib ≥ 0,3 mm/s | Réglage site |
| Courant stable | r_i < 10 % | Réglage site |

**Cause probable** : roulement fatigué ou graisse dégradée. Roulements du DR63 en motoréducteur : 6303-2Z-C3 côté A, 6203-2Z-C3 côté B, graissés à vie [7, § 4]. Un balourd ou un désalignement prolongé accélère la fatigue : « When machines are overloaded, unbalanced, or misaligned, bearings suffer the consequences » [2, p.63].

**Actions** : contrôler le roulement (bruit, jeu, échauffement). Les roulements n'étant pas regraissables, les remplacer. Rechercher un balourd (R-03) ou un désalignement (R-04) à l'origine.

**NOTE** — Les fréquences de défaut de roulement sont au-dessus de la bande utile de la chaîne d'acquisition [8, § 2]. R-05 ne détecte qu'un défaut avancé.

**Références** : « Bearing overheating », « Damaged bearings → Replace the bearings » [1, p.79].

### 6.4 R-06 — Surcharge

**Symptômes typiques** : le courant et la température augmentent ensemble, la vibration reste normale.

| Condition | Seuil | Origine |
|---|---|---|
| En charge, régime établi depuis au moins 10 min | — | [8, § 4] |
| Hausse de courant | r_i ≥ 15 % | Réglage site |
| Échauffement | d_t ≥ 8 °C | Réglage site |
| Vibration normale | d_vib < 0,45 mm/s | [1, p.60] |

**Cause probable** : couple résistant trop élevé : bourrage, charge excessive, frottement dans la machine entraînée.

**Actions** : « Measure motor current, evaluate motor application and if required, reduce the load » [1, p.79]. Comparer au courant nominal de la plaque signalétique [7, § 2].

**Références** : [1, p.79] ; moteur trop chaud par surcharge selon SEW [7, § 6].

### 6.5 R-07 — Refroidissement insuffisant

**Symptômes typiques** : le moteur chauffe alors que le courant et la vibration restent normaux.

| Condition | Seuil | Origine |
|---|---|---|
| Régime établi depuis au moins 10 min | — | [8, § 4] |
| Échauffement | d_t ≥ 8 °C | Réglage site |
| Courant peu modifié | \|r_i\| < 15 % | Réglage site |
| Vibration normale | d_vib < 0,3 mm/s | Réglage site |

**Cause probable** : entrée d'air, ailettes ou capot de ventilateur encrassés, ventilateur endommagé, température ambiante élevée.

**Actions** : nettoyer l'entrée et la sortie d'air et les ailettes ; vérifier la distance entre le capot et les parois et la température de l'air [1, p.79]. Température ambiante admissible : -20 à +40 °C [7, § 5].

### 6.6 R-08 — Défaut d'alimentation

**Symptômes typiques** : le courant mesuré est presque nul, ou très élevé, alors que le moteur tourne, ronfle et chauffe.

| Condition | Seuil | Origine |
|---|---|---|
| Régime établi | — | — |
| Courant très élevé | r_i ≥ 40 % | Réglage site |
| ou courant quasi nul, moteur en rotation | i_rms < 0,05 A et vib_rad ≥ 0,3 mm/s | Réglage site |

**Cause probable** : mauvais contact, phase manquante, fusible fondu, tension hors tolérance.

**Actions** : arrêter et consigner. Contrôler les fusibles, les raccordements et le serrage de la plaque à bornes (1,6 N·m sur DR63) [7, § 5]. Contrôler la tension du réseau.

**NOTE** — La pince ne mesure qu'une phase : un défaut sur une autre phase peut ne pas être vu [8, § 3].

**Références** : « Interrupted power supply », « Voltage unbalance at the motor terminals » [1, p.79] ; phase manquante selon SEW [7, § 6].

### 6.7 R-09 — Desserrage mécanique

**Symptômes typiques** : la vibration fait un saut brutal d'une mesure à la suivante ; cliquetis.

| Condition | Seuil | Origine |
|---|---|---|
| R-02 active | — | — |
| Saut de vibration | saut_vib ≥ 0,5 mm/s | Réglage site |

**Cause probable** : vis de fixation, bride ou support desserrés ; jeu mécanique.

**Actions** : arrêter et consigner. Resserrer aux couples prescrits (montage moteur/réducteur, vis M6 : 12 N·m) [7, § 5]. Contrôler le support.

**Références** : « Loose bolts → Retighten the bolts » [1, p.79] ; harmoniques NX et jeu [2, p.158] ; « Mechanical looseness » [3, p.27].

## 7. Règles de validité

### 7.1 R-10 — Données invalides

R-10 est prioritaire sur toutes les autres règles : aucun diagnostic n'est émis.

| Condition (une seule suffit) | Cause probable |
|---|---|
| Écart entre deux enregistrements supérieur à 2 fois la période nominale | Interruption d'acquisition, carte SD |
| Les trois vitesses vibratoires < 0,02 mm/s alors que i_rms ≥ 0,2 A | Capteur de vibration décollé ou figé |
| Accélération ≥ 98 % de la pleine échelle | Saturation de l'accéléromètre (choc) |
| t_carc < -10 °C ou > 150 °C | Sonde PT100 coupée ou en court-circuit |

**Actions** : vérifier la fixation et le câblage du capteur, la plage de l'accéléromètre, le registre de défauts du convertisseur de température [6, p.22] et la carte SD. Refaire un enregistrement.

### 7.2 R-11 — Régime transitoire

La sonde PT100 de contact met 8 à 10 min à suivre un changement de régime [8, § 4]. Pendant les 10 premières minutes d'un régime :

- la température n'est pas interprétée et les règles R-05, R-06 et R-07 sont suspendues ;
- R-02 et R-12 ne sont pas déclenchées.

### 7.3 R-12 — Anomalie sans cause identifiée

| Condition | Seuil | Origine |
|---|---|---|
| Score d'anomalie élevé | score ≥ 0,80 | Réglage site |
| Aucune règle R-03 à R-09 active, pas de régime transitoire | — | — |

**Cause** : non déterminée. Aucune cause n'est proposée.

**Actions** : transmettre à l'ingénieur méthodes. Vérifier un changement de produit, de charge ou de référence. Si un balourd faible est suspecté, réaliser un essai selon MO-BAL-01 [9].

## 8. Tableau de synthèse

| Règle | Vibration | Courant | Température | Cause probable |
|---|---|---|---|---|
| R-03 | ↑ radiale, 1X | stable | stable | Balourd |
| R-04 | ↑ axiale ou 2X | stable | stable | Désalignement |
| R-05 | ↑ lente | stable | ↑ | Roulement |
| R-06 | normale | ↑ ≥ 15 % | ↑ | Surcharge |
| R-07 | normale | stable | ↑ | Refroidissement insuffisant |
| R-08 | présente | ≈ 0 ou ↑ ≥ 40 % | ↑ possible | Alimentation |
| R-09 | saut brutal | stable | stable | Desserrage |
| R-10 | nulle ou saturée | — | aberrante | Données invalides |
| R-12 | sous seuils | — | — | Non déterminée |

## Annexe A — Conversion des unités vibratoires

Pour une vibration sinusoïdale : valeur efficace (RMS) = valeur crête × 0,707 ; 1 in/s = 25,4 mm/s.

| in/s crête | mm/s crête | mm/s RMS |
|---|---|---|
| 0,02 | 0,51 | 0,36 |
| 0,026 | 0,66 | 0,47 |
| 0,04 | 1,02 | 0,72 |

Les limites du tableau 10-1 [2, p.159] sont en in/s crête, mesurées en bande étroite à 1X. Les zones ISO 10816 [2, p.161] sont en mm/s RMS, mesure globale.
