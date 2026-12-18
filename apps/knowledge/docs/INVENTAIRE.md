# Inventaire du corpus RAG — Qualité prédictive (CESI × StorkMind)

Constitué le 11/12/2026. Dossier local : `apps/knowledge/docs/private/` (ignoré par Git : les PDF ne sont jamais versionnés, les télécharger depuis les liens ci-dessous).
Tous les PDF téléchargés sont des **PDF texte** (couche texte vérifiée page par page avec `pdftotext` : aucune page vide), donc **pas d'OCR nécessaire**. Les tableaux, en revanche, demandent le mode tableaux de Docling (voir « Points d'attention »).

> ⚠️ **Licences.** Seuls les n°4 (DOE), n°3 (DOE/FEMP), n°2 (NASA) sont des œuvres du gouvernement américain, en principe hors droit d'auteur aux États-Unis, et le n°6 est sous CC BY 4.0. Les documents fabricants (WEG, WitMotion, DFRobot) sont publics et gratuits mais **sous droit d'auteur** : ils conviennent à un usage interne (indexation locale, citation courte avec la source) mais **ne doivent pas être commités dans le dépôt GitHub public** ni redistribués. Règle simple : le dépôt contient le script de téléchargement et cet inventaire, jamais les PDF.

## Corpus indexé (16/12/2026)

**Le RAG n'indexe que des documents en français : documents publics n°10 à 13 et documents internes n°20 et suivants.** Les documents de StorkMind n'arriveront pas : le corpus est donc constitué de documents publics en français, complétés par des documents internes rédigés par l'équipe (voir ci-dessous).

**Documents internes (n° 20 à 28)** : rédigés par l'équipe, synthétiques (site, incidents, réglages et mesures inventés, aucune donnée StorkMind ou ICAM ; valeurs de plaque du moteur = valeurs de travail), sans mention « fictif » dans les PDF. Générés depuis une source unique (`docs/internes/donnees/referentiel.yaml`) avec 35 figures ; voir `docs/internes/MAINTENANCE.md`. n° 20 NT-DIAG-01 Rév. B (règles du banc, en vigueur), 21 REG-INC-01 (registre, 18 fiches), 22 MO-BAL-01 (équilibrage), 23 MAN-BANC-01 (manuel du banc), 24 GCQ-L1-01 (gamme de contrôle qualité), 25 RAP-FIA-2026-11 (rapport de fiabilité) ; pièges : 26 NT-DIAG-01 Rév. A (annulée), 27 NT-DIAG-02 (convoyeurs, distracteur), 28 RI-2026-047 (rapport **scanné**, sans couche texte : demande l'OCR). Jeu de test : `rag/eval/questions_test_v2.csv` (32 questions).

Les n°1 à 9, en anglais, ne sont plus indexés. Ils restent en référence dans `docs/private/_anglais/`, un sous-dossier que `ingest.py` ne lit pas.

## Tableau récapitulatif

| # | Fichier | Titre | Éditeur / source | Licence / conditions | Pages | Type | Tableaux / schémas |
|---|---|---|---|---|---|---|---|
| 1 | `01_WEG_moteurs_IOM_50033244_EN_p1-79.pdf` | Electric Motors — Installation, Operation and Maintenance Manual, doc. 50033244, rév. 43 (04/2026) | WEG — [PDF](https://static.weg.net/medias/downloadcenter/ha6/h39/WEG-WMO-safe-area-50033244-manual-pt-en-es.pdf) | © WEG, téléchargement public gratuit. Usage interne, citer la source. Pas de redistribution. | 79 (partie anglaise extraite ; l'original trilingue de 233 p. est dans `_original/`) | Texte | Beaucoup : tableaux de vibration, de graissage, tableau de dépannage ; schémas de montage |
| 2 | `02_NASA_RCM_Guide_2008.pdf` | Reliability-Centered Maintenance Guide for Facilities and Collateral Equipment (sept. 2008) | NASA — [PDF](https://www.nasa.gov/wp-content/uploads/2023/06/nasa-rcmguide.pdf) | Œuvre du gouvernement américain (domaine public aux É.-U., aucune mention de copyright). Certaines figures citent des sources tierces. | 472 | Texte | Nombreux tableaux (critères vibratoires, tolérances), figures |
| 3 | `03_DOE_FEMP_OM_Guide_Ch6_Predictive.pdf` | O&M Best Practices Guide, Release 3.0 — Chapitre 6 « Predictive Maintenance Technologies » (2010) | U.S. DOE / FEMP (PNNL) — [PDF](https://www1.eere.energy.gov/femp/pdfs/OM_6.pdf) | Œuvre du gouvernement américain, aucune mention de copyright | 35 | Texte | Abaque de sévérité vibratoire (fig. 6.5.1), listes de défauts, photos |
| 4 | `04_DOE_Motor_Sourcebook_2008.pdf` | Improving Motor and Drive System Performance: A Sourcebook for Industry (2008) | U.S. DOE / NREL — [PDF](https://www1.eere.energy.gov/manufacturing/tech_assistance/pdfs/motor.pdf) | Œuvre du gouvernement américain | 116 | Texte | Tableaux (tâches d'inspection), encadrés |
| 5 | `05_KAIST_DataInBrief_2023.pdf` | Jung et al., « Vibration, acoustic, temperature, and motor current dataset of rotating machine under varying operating conditions for fault diagnosis », *Data in Brief* 48 (2023) 109049, DOI 10.1016/j.dib.2023.109049 | Elsevier / KAIST — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10036499/) | **CC BY 4.0** | 12 | Texte | Tableaux des conditions d'essai, photo du banc |
| 6 | `06_MDPI_Unbalance_IM_2023.pdf` | Calderon-Uribe, Lizarraga-Morales, Guryev, « Unbalance Detection in Induction Motors through Vibration Signals Using Texture Features », *Applied Sciences* 13(10) 6137 (2023), DOI 10.3390/app13106137 | MDPI — [article](https://www.mdpi.com/2076-3417/13/10/6137) | **CC BY 4.0** | 13 | Texte (LaTeX) | Équations, tableaux de résultats, figures |
| 7 | `07_WitMotion_WTVB01-485_manual.pdf` | WTVB01-485 Vibration Sensor User Manual (v24-09-06) | WitMotion, via [sensor-test.de](https://www.sensor-test.de/assets/Fairs/2025/ProductNews/PDFs/USER-MANUAL-WTVB01-485.pdf) | Pas de mention de licence ; © fabricant implicite. Usage interne. | 42 | Texte | Tableaux de registres Modbus, schéma de câblage (image) |
| 8 | `08_MAX31865_datasheet.pdf` | MAX31865 RTD-to-Digital Converter, datasheet rév. 3 | Analog Devices — [PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/max31865.pdf) | © Analog Devices, téléchargement public. Usage interne. | 26 | Texte | Tableaux électriques, registres, schémas d'application |
| 9 | `09_DFRobot_SEN0287_wiki.txt` + `09b_DFRobot_SEN0287_arduino_guide.txt` | Gravity: Analog AC Current Sensor (5A) — fiche wiki + guide Arduino | DFRobot — [wiki](https://wiki.dfrobot.com/sen0287/), [guide](https://wiki.dfrobot.com/sen0287/docs/24411) | « © DFRobot. All rights reserved. » Usage interne. | page web (texte extrait ; HTML brut dans `_original/`) | Texte | Tableau de spécifications, code Arduino |
| 10 | `10_WEG_moteurs_IOM_50033244_FR.pdf` | Manuel d'installation, d'utilisation et de maintenance de moteurs électriques : traduction française du n°1 (code 50033244, doc. 50069265, 06/2021) | WEG — [PDF](https://static.weg.net/medias/downloadcenter/ha2/h0e/WEG-WMO-manuel-d-installation-d-utilisation-et-de-maintenance-de-moteurs-electriques-50069265-manuel-french-web.pdf) | © WEG, téléchargement public gratuit. Usage interne, citer la source. Pas de redistribution. | 56 | Texte (p. 8-9 presque vides) | Mêmes tableaux que le n°1 : limites de vibration, dépannage |
| 11 | `11_LeroySomer_moteurs_LS_4850_FR.pdf` | Moteurs asynchrones triphasés LS/LSES, FLS/FLSES, CILS, PLSES — Installation et mise en service, réf. 4850 fr - 2026.05 / i | Nidec Leroy-Somer — [PDF](https://www.leroy-somer.com/documentation_pdf/4850_fr.pdf) | © Nidec Leroy-Somer, téléchargement public gratuit. Usage interne, citer la source. Pas de redistribution. | 56 | Texte | Guide de dépannage (p. 18), maintenance préventive (p. 17 : balourds, désalignements, roulements), graissage et paliers (p. 16 et suivantes) |
| 12 | `12_ABB_Guide_Moteurs_BT_2019_FR.pdf` | Moteurs basse tension — Guide Moteurs, 4e édition (juillet 2019) | ABB — [PDF](https://library.e.abb.com/public/c4c769107642425ba14496b23dd88ec3/9AKK105285_ABB_Guide_Moteurs_REV_D_FR_07-2019.pdf) | © ABB 2019, téléchargement public gratuit. Usage interne, citer la source. | 112 | Texte | Équilibrage (§ 5.7) et limites de vibration IEC 60034-14 (§ 5.8, tableau 5.1, p. 66), isolation, échauffement, roulements |
| 13 | `13_Eduscol_TP_analyse_vibratoire_balourd_FR.pdf` | Travaux pratiques « Étude du balourd » — analyse vibratoire, éléments de correction | Eduscol STI (ministère de l'Éducation nationale) — [PDF](https://sti.eduscol.education.fr/sites/eduscol.education.fr.sti/files/ressources/pedagogiques/16376/16376-tp-1-elements-de-correction-analyse-vibratoire-balourd.pdf) | Ressource pédagogique publique ; licence à vérifier. Usage interne. | 9 | Texte | Tableau de reconnaissance des avaries (p. 9 : balourd 1 × RPM radial, désalignement 2 × RPM axial et radial, roulements en hautes fréquences) |

Les n°5 et n°8 ont été téléchargés à la main (PMC et analog.com bloquent les scripts).

## Détail par document

### 1. Manuel WEG — moteurs électriques basse tension (anglais, p. 1-79)
Le « manuel moteur » de référence du corpus : générique, à jour (2026), couvre les moteurs asynchrones à cage.
- **Contenu utile (pages = pages du PDF extrait)** : définitions dont équilibrage (p. 5) ; installation, équilibrage (§ 6.3) et alignement avec excentricité max. 0,03 mm au comparateur (§ 6.6) ; mise en service (§ 7, p. 55) ; **limites de vibration à vide selon IEC 60034-14 (tableau 7.5, p. 60 : 1,1 / 1,8 / 2,8 mm/s RMS)** et en charge avec renvoi à l'**ISO 20816-3, zones A-D (§ 7.2.2, p. 60)** ; maintenance et lubrification des roulements (§ 8, p. 62-77) ; **tableau de dépannage problème → cause → action (§ 10, p. 79)**, qui relie bruit/vibration excessifs au désalignement, au balourd, aux roulements endommagés et aux boulons desserrés.
- **Questions possibles** : « Vibration excessive en charge, causes possibles et actions ? » ; « Quelle limite de vibration à vide pour un moteur de hauteur d'axe ≤ 132 mm ? » ; « Quelle tolérance d'alignement ? » ; « Le moteur chauffe, quelles causes ? » (lien avec la PT100 et le courant).

### 2. NASA RCM Guide (2008)
Le document le plus riche pour les seuils et les procédures. Ne pas tout indexer : prioriser les chapitres 4 à 6 et 10 et les annexes E, G, H.
- **Contenu utile (pages du PDF)** : causes de défaillance des roulements de moteur (tableau 4-5, p. 45) ; tolérances d'alignement (tableaux 5-3 et 5-4, p. 59-60) ; surveillance vibratoire (§ 6.3, p. 85) ; **spécifications d'équilibrage des moteurs (tableau 10-1, p. 159)** ; **critères vibratoires des moteurs (tableau 10-2, p. 159-160)** ; **zones ISO 10816-1:1995 A/B/C/D par classe de machine (tableau 10-5, p. 161)**, avec les classes (tableaux 10-6 et 10-7, p. 162) ; annexe E « Vibration criteria » (p. 257) ; **annexe G « Alignment standard » (p. 307)** ; **annexe H « Balance standard » (p. 321)**.
- **C'est notre source licite pour les seuils ISO 10816** : le tableau 10-5 reproduit les limites de zones de l'ISO 10816-1 (0,28 à 45 mm/s RMS). La norme ISO 20816-3 elle-même est payante et n'est pas dans le corpus.
- **Questions possibles** : « 4,5 mm/s RMS sur une petite machine (classe I) : dans quelle zone ? » ; « Quelle procédure d'équilibrage ? » ; « Quelles tolérances d'alignement d'accouplement ? » ; « Quelle amplitude max. au 1X pour un moteur ? ».

### 3. DOE/FEMP — O&M Best Practices Guide, ch. 6 Maintenance prédictive
- **Contenu utile** : thermographie et défauts de roulements, d'alignement et d'équilibrage (§ 6.2) ; **analyse vibratoire avec abaque de sévérité (fig. 6.5.1, p. 25-26)** et liste des défauts détectables : balourd, désalignement, roulements, jeux (§ 6.5.3, p. 27-28) ; **analyse de la signature du courant moteur MCSA (§ 6.6, p. 30-31)**, utile pour la pince SEN0287.
- **Questions possibles** : « Quels défauts l'analyse vibratoire détecte-t-elle ? » ; « Que peut révéler le courant moteur ? » ; « Comment fixer un seuil d'alarme ? ».

### 4. DOE — Motor Sourcebook (2008)
- **Contenu utile** : maintenance de base et tableau des tâches d'inspection courantes ; **« Balance and Alignment Checks » (p. 27 du PDF)** ; outils prédictifs (analyse vibratoire, analyse de signature électrique) ; effets d'un désalignement et du « soft foot ».
- **Questions possibles** : « Quelles inspections périodiques sur un moteur ? » ; « Pourquoi un désalignement use-t-il les roulements ? ».

### 5. KAIST — Data in Brief 2023 (CC BY)
- Décrit le jeu de données public retenu par l'équipe : accéléromètres X/Y sur deux paliers, thermocouples, pinces de courant sur les 3 phases ; **balourd sur 5 niveaux (583 à 3318 mg)** sous 0, 2 et 4 N·m à 3010 tr/min.
- **Questions possibles** : « Sur quelles données le modèle a-t-il été validé ? » ; « Comment le balourd a-t-il été simulé ? ».

### 6. MDPI — Unbalance Detection in Induction Motors (CC BY)
- **Contenu utile** : définition du balourd U = m × r et fréquences caractéristiques du balourd dans un moteur asynchrone (§ 2.1, p. 3) ; banc d'essai (§ 3.1, p. 5) ; importance de la direction de mesure (§ 3.3).
- **Questions possibles** : « Pourquoi le balourd augmente-t-il la vibration à la fréquence de rotation (1X) ? » ; « Quel axe regarder pour le balourd ? ».

### 7. WitMotion WTVB01-485 — manuel utilisateur
- **Contenu utile** : plages (vitesse 0-50 mm/s, déplacement 0-30 000 µm, **fréquence 1-100 Hz**, précision ±5 % PE) ; cycle de mesure 1/10/100 Hz ; filtre passe-bas réglable (défaut 10 Hz) ; registres Modbus (vitesse X/Y/Z 0x3A-0x3C, déplacement 0x41-0x43, fréquence 0x44-0x46, température 0x40) ; procédure de déverrouillage et sauvegarde.
- **Questions possibles** : « Pourquoi le capteur ne voit-il pas les défauts de roulement haute fréquence ? » (bande limitée à 100 Hz, cohérent avec la réunion ICAM du 09/12) ; « Quelle unité pour la vitesse vibratoire ? » ; « Quel registre lire ? ».

### 8. MAX31865 — datasheet
- **Contenu utile** : conversion PT100/PT1000 en 15 bits, **détection de défauts (RTD ouverte ou en court-circuit, câble)** en 2, 3 et 4 fils, équation de Callendar-Van Dusen.
- **Questions possibles** : « La température affiche une valeur aberrante : défaut capteur ? » ; « Quelle précision attendre ? ». À compléter par la note ICAM : latence de 8 à 10 min de la PT100 au démarrage.

### 9. DFRobot SEN0287 — pince de courant AC 5 A
- **Contenu utile** : sonde 0-5 A AC, ±1 %, 50 Hz-1 kHz ; module 0,2-2,8 V, ±4 % ; code Arduino (VREF, plage de détection, conversion crête → efficace × 0,707).
- **Questions possibles** : « Comment est calculé le courant RMS ? » ; « Quelle incertitude sur la mesure de courant ? ».

## Points d'attention pour l'ingestion (Docling)
- **OCR** : tous les documents publics ont une couche texte ; seul le document interne n° 28 (scanné) demande l'OCR.
- **Tableaux** : activer l'extraction de tableaux de Docling (TableFormer). Le tableau 10-5 de la NASA (zones ISO) est mal rendu en texte brut : les lettres A-D sont décalées par rapport aux seuils. Le vérifier à la main après conversion, ou le saisir comme **règle versionnée** dans la base de règles plutôt que de compter sur le découpage.
- **Pagination** : pour WEG, NASA et DOE, la page imprimée diffère de la page PDF. Stocker les deux dans les métadonnées des passages (`page_pdf`, `page_label`) pour que les citations soient vérifiables.
- **Langue** : **le corpus final sera entièrement en français.** Les documents de cet inventaire, en anglais, forment un corpus de développement provisoire. Tant qu'on l'utilise, BM25 seul rate les correspondances français → anglais. Pour le corpus final, il faudra des embeddings qui gèrent bien le français et une racinisation française pour BM25 (FTS5 n'en propose pas).
- **Taille** : NASA (472 p.) dominera l'index ; filtrer les chapitres utiles pour limiter le bruit.

## Ce qui doit venir de l'équipe ou de StorkMind
1. **Liste des documents autorisés par StorkMind** : notices internes, procédures maintenance/qualité réelles ou anonymisées.
2. **Fiche technique du moteur du banc ICAM** (moteur monocylindre : plaque signalétique, puissance, vitesse nominale) : à demander à l'ICAM. Sans elle, impossible de dire quelle classe ISO ou quelle limite WEG s'applique.
3. **Fiche qualité fictive** (équipe scénario) : historique d'incidents, non-conformités, actions correctives, pour les questions de type « historique ».
4. **Règles signaux → causes versionnées** (R-01, R-02, R-03 balourd…) : identifiant, version, conditions (axe, RMS, courant, régime à vide/en charge), cause, action, source (doc + page de ce corpus).
5. **Procédure d'équilibrage et d'alignement du banc** (même courte) si l'ICAM en a une, plus réaliste qu'un guide général.
6. Optionnel : **norme ISO 20816-3** si l'école y a accès via sa bibliothèque (AFNOR/Cobaz). Usage interne seulement, non redistribuable.
