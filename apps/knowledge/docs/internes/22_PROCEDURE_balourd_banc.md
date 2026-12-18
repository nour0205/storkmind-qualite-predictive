{% set eq = r.equilibrage %}{% set c = eq.calc_exemple %}{% set m = r.moteur %}
{% set w = r.docs_publics.weg %}{% set ls = r.docs_publics.leroy %}{% set abb = r.docs_publics.abb %}{% set edu = r.docs_publics.eduscol %}
---
numero: MO-BAL-01
type: Mode opératoire
titre: "Équilibrage : création d'un balourd d'essai et correction d'un balourd"
revision: "B"
date: "18/12/2026"
equipement: "Banc BANC-ICAM-01 et convoyeurs MR-L1-01 à MR-L1-03 — motoréducteurs SEW WF20 DR63M4"
redige: "{{ r.personnes.methodes.nom }} ({{ r.site.service_methodes }})"
verifie: "{{ r.personnes.maintenance.nom }} ({{ r.personnes.maintenance.role }})"
approuve: "{{ r.personnes.qualite.nom }} ({{ r.personnes.qualite.role }})"
diffusion: "{{ r.site.service_maintenance }}, opérateurs du banc d'essai"
revisions:
  - ["A", "01/09/2026", "Création.", "{{ r.personnes.methodes.nom }}"]
  - ["B", "18/12/2026", "Masses d'essai adaptées au rapport de réduction i = {{ m.rapport_i | fr }} ; niveau 3 retiré du plan d'essai (INC-2026-012) ; ajout de l'exemple chiffré des quatre lancers.", "{{ r.personnes.methodes.nom }}"]
---

# Équilibrage : création d'un balourd d'essai et correction d'un balourd

## 1. Objet et domaine d'application

Ce mode opératoire décrit comment :

- créer sur le banc BANC-ICAM-01 un balourd calibré et reproductible, pour enregistrer des données de défaut étiquetées ;
- corriger un balourd sur le banc ou sur un convoyeur MR-L1 : retrait d'une masse d'essai, ou équilibrage sur site d'un balourd réel par la méthode des quatre lancers.

Il constitue l'action de la règle R-03 des notes NT-DIAG-01 et NT-DIAG-02 [5].

## 2. Documents de référence

{{ tab("Documents de référence") }}
| Réf. | Document | Fichier |
|---|---|---|
| [1] | {{ w.titre }} | {{ w.fichier }} |
| [2] | {{ abb.titre }} | {{ abb.fichier }} |
| [3] | {{ edu.titre }} | {{ edu.fichier }} |
| [4] | ISO 21940-11, *Vibrations mécaniques — Équilibrage des rotors*, qualités d'équilibrage G | Norme non détenue : valeurs reprises au § 8.3 |
| [5] | NT-DIAG-01, Règles de diagnostic du banc d'essai BANC-ICAM-01 | 20_REGLES_diagnostic_banc.pdf |
| [6] | REG-INC-01, Registre des incidents des motoréducteurs DR63 | 21_REGISTRE_incidents_DR63.pdf |
| [7] | MAN-BANC-01, Manuel du banc d'essai BANC-ICAM-01 | 23_MANUEL_banc_essai.pdf |

## 3. Définitions

{{ tab("Définitions") }}
| Terme | Définition |
|---|---|
| Balourd | Déplacement du centre de masse d'un rotor hors de son axe de rotation. Il se chiffre par U = m × r, en g·mm. |
| 1X | Fréquence de rotation de l'arbre considéré. Le balourd produit une vibration à 1X, surtout radiale [3, p.{{ edu.pages.avaries }}]. |
| Force tournante | F = m × r × ω², avec ω = 2π × n / 60 (n en tr/min). La force croît avec le carré de la vitesse. |
| Classe G | Qualité d'équilibrage : produit e_per × ω en mm/s [4]. Balourd résiduel admissible : U_per = M × e_per. |
| Demi-clavette | Clavette de demi-hauteur utilisée pour équilibrer une pièce clavetée [1, p.25, § 6.3]. |

## 4. Sécurité

**ATTENTION** — Une masse mal fixée peut être éjectée. Ne jamais démarrer sans avoir contrôlé le serrage de chaque masse et la mise en place du carter de protection.

1. Consigner électriquement avant tout montage ou démontage de masse ; vérifier l'absence de tension.
2. Aucune personne dans le plan de rotation du disque pendant la marche.
3. Monter les niveaux de balourd par ordre croissant.
4. Arrêter dès que la vibration atteint la zone D (≥ 4,5 mm/s RMS) et au plus tard à {{ r.arret_immediat_mm_s | fr }} mm/s RMS [5, § 5.1]. Ne pas reconduire un niveau qui a atteint la zone D.
5. La surface du moteur peut dépasser 60 °C en fonctionnement.

## 5. Matériel

{{ tab("Matériel et outillage") }}
| Désignation | Caractéristiques |
|---|---|
| Disque d'essai | {{ eq.disque.materiau }}, {{ eq.disque.masse_kg | fr(2) }} kg, monté sur l'arbre de sortie avec une demi-clavette ; {{ eq.disque.trous }} trous taraudés M4 tous les {{ eq.disque.pas_deg }}° sur un rayon r = {{ eq.disque.rayon_mm }} mm ; repère peint à 0° |
| Masses d'essai | Vis M4 acier classe 8.8 minimum, rondelles, écrou frein ; masse réelle pesée |
| Balance | Résolution 0,01 g |
| Outillage | Clé dynamométrique, frein-filet, marqueur |
| Protection | Carter transparent autour du disque |
| Acquisition | Chaîne du banc décrite dans MAN-BANC-01 [7] |

Les masses sont vissées et freinées. Les masses collées sont interdites.

{{ fig("bal_disque", "Disque d'essai vu côté sortie : repère 0°, numérotation des trous et sens de rotation", 55) }}

## 6. Données d'entrée

{{ tab("Données d'entrée") }}
| Donnée | Valeur | Source |
|---|---|---|
| Vitesse nominale du moteur | {{ m.vitesse_tr_min | fr }} tr/min | Plaque signalétique [7] |
| Rapport de réduction i du réducteur SPIROPLAN W20 | {{ m.rapport_i | fr }} | Plaque signalétique [7] |
| Vitesse de l'arbre de sortie | {{ m.vitesse_sortie_tr_min }} tr/min, soit 1X = {{ m.frequence_1x_sortie_hz | fr(2) }} Hz | Calcul |
| Cadence d'acquisition de l'accéléromètre | {{ r.acquisition.cadence_vibration_hz }} éch./s | [7] |

**NOTE — Montage sur l'arbre de sortie.** Le moteur est à bride sur le réducteur et son arbre n'est pas accessible : le disque d'essai se monte sur l'arbre de sortie, qui tourne {{ m.rapport_i | fr }} fois moins vite que le moteur. La force produite par une même masse y est environ {{ (m.rapport_i ** 2) | round | int }} fois plus faible, d'où des masses d'essai plus lourdes qu'en équilibrage d'un rotor moteur.

## 7. Création d'un balourd calibré

### 7.1 Niveaux de balourd

{{ tab("Niveaux de balourd d'essai (r = " ~ eq.disque.rayon_mm ~ " mm)") }}
| Niveau | Masse | U = m × r | Force à {{ m.vitesse_sortie_tr_min }} tr/min | Effet attendu | Essai de référence |
|---|---|---|---|---|---|
{% for n in eq.niveaux %}
| {{ n.niveau }} | {{ n.masse_g }} g | {{ n.u | fr }} g·mm | {{ n.force_sortie_n | fr(2) }} N | {{ n.effet }} | {{ n.incident }} |
{% endfor %}

Règle d'ajustement : le niveau 1 doit dépasser juste le seuil d'alerte R-02 et le niveau le plus élevé doit rester en zone C.

{{ fig("bal_masse", "Montage d'une masse d'essai sur le disque, carter de protection en place") }}

### 7.2 Enregistrement de référence

Avant tout essai, sans masse :

1. Enregistrer au moins trois sessions à vide et trois sessions en charge.
2. Chaque session dure au moins 15 min, dont 10 min de stabilisation thermique [5, § 7.2].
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

{{ tab("Champs d'étiquetage d'une session") }}
| Champ | Exemple |
|---|---|
| session_id | BAL-2026-11-05-02 |
| label | sain, balourd_n0, balourd_n1, balourd_n2 |
| masse_g | 25,02 |
| rayon_mm | {{ eq.disque.rayon_mm }} |
| angle_deg | 0 |
| regime | a_vide, en_charge |
| operateur | Initiales |

Seules les sessions « sain » servent à l'apprentissage du modèle de surveillance ; les sessions de balourd servent à son évaluation.

## 8. Correction d'un balourd

### 8.1 Balourd d'essai

Retirer la masse d'essai (§ 7.3, étapes 7 et 8) et vérifier le retour à la référence.

### 8.2 Balourd réel : équilibrage sur site en un plan, méthode des quatre lancers

Cette méthode n'utilise que l'amplitude de la vibration à 1X de l'arbre déséquilibré. Elle ne nécessite pas de mesure de phase. Sur un convoyeur, la pièce corrigée est le plateau ou la poulie : la masse de correction se pose sur sa jante, au rayon disponible.

1. **Lancer 0** : mesurer l'amplitude initiale V0.
2. Choisir une masse d'essai m_t qui modifie nettement la vibration (au moins 20 à 30 % de V0).
3. **Lancers 1, 2 et 3** : monter m_t successivement à 0°, 120° et 240°, au même rayon. Mesurer V1, V2 et V3.
4. Effet de la masse d'essai seule : T² = (V1² + V2² + V3²) / 3 − V0².
5. Angle du balourd d'origine : φ = argument de V1²·e^(i·0°) + V2²·e^(i·120°) + V3²·e^(i·240°), compté dans le sens de numérotation des trous.
6. Masse de correction : m_c = m_t × V0 / T, à placer à φ + 180°, au même rayon. Si l'angle tombe entre deux trous, répartir m_c sur les deux trous voisins au prorata de l'écart angulaire.
7. **Lancer de contrôle** : retirer m_t, monter m_c, mesurer. Recommencer à partir du nouvel état si la vibration reste trop élevée.

{{ fig("bal_logigramme", "Logigramme de l'équilibrage sur site") }}

**Exemple chiffré** ({{ c.v0 | fr(2) }} mm/s mesurés sur le banc, masse d'essai de {{ c.masse_essai_g }} g à {{ c.rayon_mm }} mm) :

{{ tab("Relevé des lancers de l'exemple") }}
| Lancer | Position de la masse d'essai | Amplitude à 1X (mm/s RMS) |
|---|---|---|
| 0 | Sans masse | {{ c.v0 | fr(2) }} |
| 1 | 0° | {{ c.v1 | fr(2) }} |
| 2 | 120° | {{ c.v2 | fr(2) }} |
| 3 | 240° | {{ c.v3 | fr(2) }} |

Résultat : T = {{ c.t | fr(2) }} mm/s ; φ = {{ c.phi }}° ; m_c = {{ c.mc | fr(1) }} g à {{ c.angle_corr }}°, répartie en {{ c.m_bas | fr(1) }} g au trou {{ c.trou_bas }}° et {{ c.m_haut | fr(1) }} g au trou {{ c.trou_haut }}°.

{{ fig("bal_polaire", "Construction graphique des quatre lancers de l'exemple : cercle V0 et cercles V1 à V3", 60) }}

{{ fig("bal_spectre", "Spectre de vitesse vibratoire de l'exemple, avant et après équilibrage") }}

### 8.3 Critères d'acceptation

{{ tab("Critères d'acceptation après correction") }}
| Critère | Valeur | Origine |
|---|---|---|
| Niveau global | Zone A ou B (< {{ eq.criteres.niveau_global_max | fr }} mm/s RMS) et sous le seuil R-02 | [5, § 5] |
| Retour à la référence | vib_rad ≤ ref_vib + 0,15 mm/s | Réglage site |
| Amplitude à 1X, bande étroite | ≤ {{ eq.criteres.amplitude_1x_max_crete | fr(2) }} mm/s crête | Réglage site |
| Balourd résiduel | ≤ U_per de la classe {{ eq.criteres.classe_g }} | [4] |

Exemple de calcul de U_per pour le disque d'essai ({{ eq.disque.masse_kg | fr(2) }} kg à {{ m.vitesse_sortie_tr_min }} tr/min, ω ≈ {{ eq.omega_sortie | fr(1) }} rad/s) en {{ eq.criteres.classe_g }} : e_per = 6,3 / {{ eq.omega_sortie | fr(1) }} ≈ {{ eq.e_per_mm | fr(2) }} mm, donc U_per ≈ {{ eq.u_per_gmm | round | int }} g·mm.

La déviation d'équilibrage maximale est enregistrée dans le rapport d'intervention [1, p.26].

## 9. Enregistrements

Chaque essai ou correction donne lieu à une fiche dans le registre REG-INC-01 [6]. Une correction de balourd réel donne lieu en plus à un rapport d'intervention RI signé par l'intervenant.

{{ tab("Contenu minimal d'un enregistrement") }}
| Champ | Exemple |
|---|---|
| Date, opérateur | 05/11/2026, initiales |
| Régime | En charge |
| Masse réelle, rayon, angle | 25,02 g ; {{ eq.disque.rayon_mm }} mm ; 0° |
| Vibration radiale / axiale | 2,4 / 0,6 mm/s RMS |
| Règles déclenchées, zone | R-02, R-03 ; zone C |
| Vibration après retrait ou correction | 0,86 mm/s RMS (référence 0,85) |
