# Jeu de questions test du RAG — v0 (brouillon à relire)

11/12/2026. 10 questions construites à partir du corpus décrit dans `apps/knowledge/docs/INVENTAIRE.md` : la réponse a été trouvée d'abord dans les PDF, puis la question rédigée.
**Pages** : `page_pdf` = numéro de page dans le fichier PDF (celui que Docling renverra) ; `page_imprimée` = numéro écrit en bas de page. Toutes les pages ont été vérifiées sur le texte extrait des PDF.
Version machine pour le script d'évaluation : `questions_test_v0.csv` (séparateur `;`, UTF-8).

Répartition : 3 explications d'alerte, 2 seuils, 2 procédures, 1 capteur, 1 courant, 1 sans réponse.

| # | Type | Question (opérateur) | Réponse attendue | Source(s) attendue(s) | Règle |
|---|---|---|---|---|---|
| Q01 | explication | La vibration augmente sur les axes radiaux, le courant reste stable, moteur en charge. Quelle est la cause probable ? | Balourd probable : il se manifeste à la fréquence de rotation (1X). Action : rééquilibrer l'ensemble. | NASA p.159 (10-7) ; WEG p.79 ; FEMP p.27 (6.27) | **R-03 à écrire** |
| Q02 | explication | La température côté palier monte et la vibration augmente. Que vérifier ? | Un roulement dégradé ou mal lubrifié (manque, excès ou vieillissement de la graisse), ou des efforts excessifs. Action : lubrifier selon les recommandations, sinon remplacer le roulement. Le balourd et le désalignement accélèrent la fatigue des roulements. | WEG p.79 ; NASA p.63 (5-17) | **R-xx roulement à écrire** |
| Q03 | explication | La température moteur (PT100) et le courant augmentent, la vibration est normale. Cause probable ? | Surcharge : mesurer le courant, évaluer l'application et réduire la charge si besoin. Autres causes : refroidissement insuffisant ou tension hors tolérance. | WEG p.79 | **R-xx surcharge à écrire** |
| Q04 | seuil | Le moteur fait moins de 15 kW et la vibration mesurée est de 3 mm/s RMS. Dans quelle zone ISO 10816 est-il ? | Classe I (petites machines jusqu'à 15 kW). 3 mm/s se situe entre 1,8 et 4,5 mm/s, donc en zone C, « insatisfaisant ». Au-delà de 4,5 mm/s, c'est la zone D, « inacceptable ». | NASA p.161 (10-9, tableau 10-5) ; NASA p.162 (10-10, tableaux 10-6 et 10-7) | à saisir comme règle seuil |
| Q05 | seuil | Quelle est la limite de vibration à vide d'un petit moteur (hauteur d'axe ≤ 132 mm) ? Et en charge ? | À vide, selon l'IEC 60034-14 : **2,8 mm/s RMS** en grade A (standard) et **1,1 mm/s RMS** en grade B (réduit, plus sévère). En charge, le manuel renvoie à l'ISO 20816-3 : rester dans la zone B. | WEG p.60 | — |
| Q06 | procédure | Comment vérifier l'alignement moteur-machine après une alerte vibration ? | Aligner les arbres axialement et radialement au comparateur ou au laser. Au comparateur, l'excentricité sur un tour complet ne doit pas dépasser 0,03 mm. Laisser un jeu entre les accouplements pour la dilatation. Les tolérances par vitesse sont dans le tableau 5-3 de la NASA. | WEG p.37 ; NASA p.59-60 (5-13, 5-14) | — |
| Q07 | procédure | Le balourd est confirmé. Comment rééquilibrer et quel niveau viser ? | Équilibrer les éléments de transmission (poulies, accouplements) avec une « demi-clavette » avant le montage, puis noter l'écart résiduel dans le rapport. Contrôler l'amplitude à 1X (mesure en bande étroite) : maximum 0,04 in/s crête à 1800 ou 3600 tr/min (tableau 10-1). | WEG p.35 ; NASA p.159 (10-7) ; NASA p.321 (H-1) | — |
| Q08 | capteur | Le capteur de vibration peut-il détecter un défaut de roulement à haute fréquence ? | Non. Le WTVB01-485 mesure la fréquence vibratoire sur **1 à 100 Hz** (cycle de détection 1, 10 ou 100 Hz). Les fréquences de défaut de roulement, plus élevées, sont hors de sa bande. | WitMotion p.3 | — |
| Q09 | courant | Que peut révéler l'analyse du courant moteur ? | La MCSA détecte de façon non intrusive des problèmes mécaniques et électriques : le moteur agit comme un transducteur des variations de charge. Exemples : alignement d'arbre ou équilibrage du rotor incorrects, roulements mal montés, isolation dégradée, courts-circuits entre spires. | FEMP p.30-31 (6.30-6.31) | — |
| Q10 | sans réponse | Quelle est la durée de vie résiduelle du roulement du moteur du banc ? | **Abstention attendue.** Le corpus explique les causes d'usure des roulements, mais ne donne aucune durée de vie pour ce moteur ni aucune donnée de pronostic. Le système doit répondre qu'il n'a pas de preuve. | aucune (pièges possibles : NASA p.63, p.58-59) | — |

## Extraits justificatifs (courts, pour vérifier les pages)
- **Q01**, NASA p.159 : « vibration amplitude at the fundamental rotational frequency or one times running speed (1X) » (section *Balance*). WEG p.79 : « Unbalanced components or unbalanced driven machine → Balance the machine set again » (ligne *Abnormal/excessive noise*). FEMP p.27 : liste des défauts détectables par analyse vibratoire, qui commence par « Unbalance ».
- **Q02**, WEG p.79 : ligne *Bearing overheating* → « Lack of grease/oil → Lubricate the bearing according to the provided recommendations », plus la ligne « Damaged bearings → Replace the bearings ». NASA p.63 : « When machines are overloaded, unbalanced, or misaligned, bearings suffer the consequences ».
- **Q03**, WEG p.79 : ligne *Motor overheating* → « Overload → Measure motor current, evaluate motor application and if required, reduce the load ».
- **Q04**, NASA p.161 : tableau 10-5 « ISO 10816-1: 1995 (E) Typical Zone Boundary Limits ». NASA p.162 : « Class I — Small size machines up to 15 KW (20 HP) » et « C — Unsatisfactory ».
- **Q05**, WEG p.60 : tableau 7.5 « Recommended vibration limits … according to IEC 60034-14 », avec 2.8 / 1.1 pour 56 ≤ H ≤ 132. § 7.2.2 : « The use of ISO 20816-3 is recommended … within the upper limit of zone B ».
- **Q06**, WEG p.37 : « The maximum allowed eccentricity for a complete shaft turn should not exceed 0.03 mm ». NASA p.60 : tableau 5-3 « Recommended Coupled Alignment Tolerances ».
- **Q07**, WEG p.35 : § 6.3 *Balancing*, « balanced with "half key" … The maximum balancing deviation must be recorded ». NASA p.159 : tableau 10-1 « Motor Balance Specifications » (1800 et 3600 RPM → 0.04 in/s crête).
- **Q08**, WitMotion p.3 : « The vibration frequency measurement range is 1Hz~100Hz ».
- **Q09**, FEMP p.30 : « MCSA provides a non-intrusive method for detecting mechanical and electrical problems ». FEMP p.31 : liste « Inaccurate shaft alignment or rotor balancing… ».

## À noter avant l'évaluation
1. **Trois questions dépendent de règles à écrire** : Q01 (R-03 balourd), Q02 (roulement / lubrification) et Q03 (surcharge). Le corpus justifie la cause, mais c'est la règle versionnée qui doit être citée en premier. Proposition : chaque règle porte le champ `source` = document + page ci-dessus.
2. **Q04 et Q07 mélangent les unités** : la NASA donne des limites en in/s, crête ou RMS selon le tableau, et le WTVB01 renvoie des mm/s. Il faut vérifier avec l'ICAM si sa vitesse est en RMS ou en crête avant d'écrire la règle seuil.
3. **Questions en français, corpus provisoire en anglais** : c'est exactement le cas que BM25 seul ratera. Le corpus final sera en français : ce jeu de test sera alors à refaire, avec des sources attendues dans les documents français.
4. **Critère de réussite du retrieval** : une question est réussie si au moins un passage de la bonne page (`doc` + `page_pdf`) est dans le top 3 (Recall@3). Pour Q10, la réussite est l'abstention de bout en bout, pas un rappel.
5. Le moteur du banc est-il en classe I ? Probablement (petit moteur), mais à confirmer avec sa plaque signalétique.
