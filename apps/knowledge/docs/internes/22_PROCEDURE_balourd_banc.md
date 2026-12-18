---
numero: MO-BAL-01
type: Mode opératoire
titre: Création et correction d'un balourd sur le banc BANC-ICAM-01
revision: A
date: 16/12/2026
equipement: Banc BANC-ICAM-01 — motoréducteur SEW WF20 DR63M4
redige: Équipe projet CESI
verifie: —
approuve: —
diffusion: Équipe projet, opérateurs du banc
revisions:
  - [A, 16/12/2026, Création., Équipe projet]
---

# Création et correction d'un balourd sur le banc BANC-ICAM-01

## 1. Objet et domaine d'application

Ce mode opératoire décrit comment :

- créer sur le banc BANC-ICAM-01 un balourd calibré et reproductible, pour enregistrer des données de défaut étiquetées ;
- corriger un balourd : retrait d'une masse d'essai ou équilibrage sur site d'un balourd réel.

Il constitue l'action de la règle R-03 de la note NT-DIAG-01 [7].

## 2. Documents de référence

| Réf. | Document | Fichier |
|---|---|---|
| [1] | WEG, *Electric Motors — Installation, Operation and Maintenance Manual*, doc. 50033244 | 01_WEG_moteurs_IOM_50033244_EN_p1-79.pdf |
| [2] | NASA, *Reliability-Centered Maintenance Guide* (2008), annexe H « Balance Standard » | 02_NASA_RCM_Guide_2008.pdf |
| [3] | Jung et al., *Vibration, acoustic, temperature, and motor current dataset of rotating machine*, Data in Brief 48 (2023) | 05_KAIST_DataInBrief_2023.pdf |
| [4] | Calderon-Uribe et al., *Unbalance Detection in Induction Motors through Vibration Signals* (2023) | 06_MDPI_Unbalance_IM_2023.pdf |
| [5] | Fiche moteur du banc — SEW WF20 DR63M4 | 10_FICHE_moteur_banc_ICAM_SEW_WF20_DR63M4.md |
| [6] | Fiche capteurs et chaîne d'acquisition du banc | 11_FICHE_capteurs_chaine_acquisition_banc_ICAM.md |
| [7] | NT-DIAG-01, Règles de diagnostic des motoréducteurs DR63 | 20_REGLES_diagnostic_banc.pdf |
| [8] | REG-INC-01, Registre des incidents des motoréducteurs DR63 | 21_REGISTRE_incidents_DR63.pdf |

## 3. Définitions

| Terme | Définition |
|---|---|
| Balourd | Déplacement du centre de masse d'un rotor hors de son axe de rotation. Il se chiffre par U = m × r, en g·mm [4, p.3, § 2.1]. |
| 1X | Fréquence de rotation de l'arbre considéré. Le balourd produit une vibration à 1X, surtout radiale [2, p.158]. |
| Force tournante | F = m × r × ω², avec ω = 2π × n / 60 (n en tr/min). La force croît avec le carré de la vitesse. |
| Classe G | Qualité d'équilibrage selon l'ISO 1940/1 : produit e_per × ω en mm/s [2, p.324-325, tableau H-2]. Balourd résiduel admissible : U_per = M × G / ω. |
| Demi-clavette | Clavette de demi-hauteur utilisée pour équilibrer une pièce clavetée [2, p.326, § 3.3]. |

## 4. Sécurité

**ATTENTION** — Une masse mal fixée peut être éjectée. Ne jamais démarrer le banc sans avoir contrôlé le serrage de chaque masse et la mise en place du carter de protection.

1. Consigner électriquement le banc avant tout montage ou démontage de masse ; vérifier l'absence de tension.
2. Aucune personne dans le plan de rotation du disque pendant la marche.
3. Monter les niveaux de balourd par ordre croissant.
4. Arrêter dès que la vibration atteint la zone D (≥ 4,5 mm/s RMS) et au plus tard à 5,6 mm/s RMS [7, § 5.1]. Ne pas reconduire un niveau qui a atteint la zone D.
5. La surface du moteur peut dépasser 60 °C en fonctionnement [5, § 5].
6. En cas de bruit, de vibration ou d'échauffement anormal, mettre hors tension et rechercher la cause [5, § 6].

## 5. Matériel

| Désignation | Caractéristiques |
|---|---|
| Disque d'essai | Acier ou aluminium, monté sur l'arbre avec une demi-clavette ; 12 trous taraudés M4 tous les 30° sur un rayon r = 40 mm ; repère peint à 0° |
| Masses d'essai | Vis M4 acier classe 8.8 minimum, rondelles, écrou frein ; masse réelle pesée |
| Balance | Résolution 0,01 g |
| Outillage | Clé dynamométrique, frein-filet, marqueur |
| Protection | Carter transparent autour du disque |
| Acquisition | Accéléromètre MPU6050, pince SEN0287, sonde PT100, Arduino Mega et carte SD [6] |
| Option | Capteur de top-tour (fourche optique ou bande réfléchissante) pour la mesure de phase |

Les masses sont vissées et freinées. Les masses collées sont interdites [2, p.326, § 3.4].

## 6. Données d'entrée

| Donnée | Valeur | Source |
|---|---|---|
| Vitesse nominale du moteur | À relever sur la plaque (≈ 1400 tr/min attendu pour un 4 pôles à 50 Hz) | [5, § 2] |
| Rapport de réduction i du réducteur SPIROPLAN W20 | À relever | [5, § 2] |
| Masse du disque et de la pièce entraînée | À relever | — |
| Cadence d'acquisition de l'accéléromètre | À relever | [6, § 2] |

**NOTE — Montage sur l'arbre de sortie.** Le moteur est à bride sur le réducteur et son arbre n'est pas accessible : le disque d'essai se monte sur l'arbre de sortie, qui tourne n / i. La force produite par une même masse est alors beaucoup plus faible qu'à la vitesse du moteur. Exemple pour 10 g à 50 mm et n = 1400 tr/min :

| Rapport i | Vitesse de sortie (tr/min) | 1X (Hz) | Force tournante (N) |
|---|---|---|---|
| 1 (arbre moteur) | 1400 | 23,3 | 10,7 |
| 10 | 140 | 2,3 | 0,11 |
| 20 | 70 | 1,2 | 0,03 |
| 40 | 35 | 0,6 | 0,007 |

Les masses du tableau 7.1 sont à ajuster en fonction du rapport i réel.

## 7. Création d'un balourd calibré

### 7.1 Niveaux de balourd

| Niveau | Masse | Rayon | U = m × r | Effet attendu |
|---|---|---|---|---|
| 0 | 2 g | 40 mm | 80 g·mm | Sous le seuil d'alerte R-02 |
| 1 | 5 g | 40 mm | 200 g·mm | Alerte R-02 et R-03, zone B |
| 2 | 10 g | 40 mm | 400 g·mm | Alerte R-02 et R-03, zone C |
| 3 | 20 g | 40 mm | 800 g·mm | Zone D : essai interrompu (voir REG-INC-01, INC-2026-012) |

Règle d'ajustement : le niveau 1 doit dépasser juste la référence + 0,45 mm/s (seuil R-02) et le niveau le plus élevé doit rester en zone C.

Pour comparaison, le jeu de données de référence KAIST utilise des masses de 583 à 3318 mg sur un disque du rotor, à 3010 tr/min, sous 0, 2 et 4 N·m [3, p.15 et p.17, tableau 2].

### 7.2 Enregistrement de référence

Avant tout essai, sans masse :

1. Enregistrer au moins trois sessions à vide et trois sessions en charge.
2. Chaque session dure au moins 15 min, dont 10 min de stabilisation thermique [7, § 7.2].
3. Les médianes de ces sessions donnent ref_vib, ref_i et ref_t pour chaque régime.

### 7.3 Déroulé d'un essai

1. Consigner le banc.
2. Peser la masse. Noter la masse réelle.
3. Monter la masse au trou 0° avec frein-filet ; serrer.
4. Noter : masse, rayon, angle, régime, heure.
5. Déconsigner, démarrer, attendre 10 min de régime établi.
6. Enregistrer au moins 5 min.
7. Arrêter, consigner, retirer la masse.
8. Enregistrer 5 min sans masse et vérifier le retour à la référence (écart < 0,1 mm/s).
9. Répéter pour chaque niveau, à vide et en charge.
10. Au niveau 1, refaire l'essai aux positions 90° et 180°. Un écart important entre positions révèle un balourd résiduel du banc, à noter.

### 7.4 Étiquetage des enregistrements

Chaque session est décrite par les champs suivants :

| Champ | Exemple |
|---|---|
| session_id | BAL-2026-11-05-02 |
| label | sain, balourd_n0, balourd_n1, balourd_n2, balourd_n3 |
| masse_g | 10,02 |
| rayon_mm | 40 |
| angle_deg | 0 |
| regime | a_vide, en_charge |
| heure_debut, heure_fin | 14:02, 14:19 |
| operateur | Initiales |

Seules les sessions « sain » servent à l'apprentissage du modèle de surveillance ; les sessions de balourd servent à son évaluation.

## 8. Correction d'un balourd

### 8.1 Balourd d'essai

Retirer la masse d'essai (§ 7.3, étapes 7 et 8) et vérifier le retour à la référence.

### 8.2 Balourd réel : équilibrage sur site en un plan, méthode des quatre lancers

Cette méthode n'utilise que l'amplitude de la vibration à 1X (à défaut, la vitesse efficace radiale). Elle ne nécessite pas de mesure de phase.

1. **Lancer 0** : mesurer l'amplitude initiale V0.
2. Choisir une masse d'essai m_t qui modifie nettement la vibration (au moins 20 à 30 % de V0).
3. **Lancers 1, 2 et 3** : monter m_t successivement à 0°, 120° et 240°, au même rayon. Mesurer V1, V2 et V3.
4. Effet de la masse d'essai seule : T² = (V1² + V2² + V3²) / 3 − V0².
5. Angle du balourd d'origine : φ = argument de V1²·e^(i·0°) + V2²·e^(i·120°) + V3²·e^(i·240°), compté dans le sens de numérotation des trous.
6. Masse de correction : m_c = m_t × V0 / T, à placer à φ + 180°, au même rayon. Si l'angle tombe entre deux trous, répartir m_c sur les deux trous voisins.
7. **Lancer de contrôle** : retirer m_t, monter m_c, mesurer. Recommencer à partir du nouvel état si la vibration reste trop élevée.

### 8.3 Critères d'acceptation

| Critère | Valeur | Référence |
|---|---|---|
| Niveau global | Zone A ou B (< 1,8 mm/s RMS) et sous le seuil R-02 | [7, § 5] |
| Amplitude à 1X, bande étroite | ≤ 0,026 in/s crête (≈ 0,66 mm/s crête) | [2, p.159, tableau 10-1] |
| Balourd résiduel | ≤ U_per de la classe G6.3 | [2, p.324-325] |

Exemple de calcul de U_per : rotor de 1 kg à 1400 tr/min (ω ≈ 146,6 rad/s) en G6.3 : e_per = 6,3 / 146,6 ≈ 0,043 mm, donc U_per ≈ 43 g·mm.

L'écart d'équilibrage résiduel est consigné dans le rapport d'intervention [1, p.35, § 6.3].

## 9. Enregistrements

Chaque essai ou correction donne lieu à une fiche dans le registre REG-INC-01 [8].

| Champ | Exemple |
|---|---|
| Date, opérateur | 05/11/2026, initiales |
| Régime | En charge |
| Masse réelle, rayon, angle | 10,02 g ; 40 mm ; 0° |
| Vibration radiale / axiale | 2,4 / 0,6 mm/s RMS |
| Règles déclenchées, zone | R-02, R-03 ; zone C |
| Vibration après retrait | 0,86 mm/s RMS (référence 0,85) |
