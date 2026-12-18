"""Jeu de questions test v2 sur les documents internes : écrit ../../rag/eval/questions_test_v2.csv.

Les pages (page du fichier PDF) sont retrouvées dans les PDF générés à partir d'un extrait de texte
(marqueur) : relancer ce script après tout changement de pagination. Les réponses attendues
viennent du référentiel ; celles de type « figure » ne figurent que dans une figure.
Usage : python questions_v2.py
"""
import csv, subprocess, sys, re
from pathlib import Path
ICI = Path(__file__).resolve().parent
PRIV = ICI.parent / "private"
cache={}
def pages(doc):
    if doc not in cache:
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',PRIV/doc],capture_output=True,text=True).stdout).group(1))
        cache[doc]=[subprocess.run(['pdftotext','-f',str(i),'-l',str(i),PRIV/doc,'-'],capture_output=True,text=True).stdout for i in range(1,n+1)]
    return cache[doc]
def page(doc, marker, nth=1):
    if marker.startswith('p='): return int(marker[2:])
    norm=lambda x: ' '.join(x.replace('\u2019',"'").replace("’","'").split())
    hits=[i+1 for i,t in enumerate(pages(doc)) if norm(marker) in norm(t)]
    if not hits: sys.exit(f'marqueur introuvable : {doc} « {marker} »')
    return hits[nth-1]
D20='20_REGLES_diagnostic_banc.pdf';D21='21_REGISTRE_incidents_DR63.pdf';D22='22_PROCEDURE_balourd_banc.pdf';D23='23_MANUEL_banc_essai.pdf'
D24='24_GAMME_controle_qualite_L1.pdf';D25='25_RAPPORT_fiabilite_2026-11.pdf';D26='26_REGLES_diagnostic_banc_revA.pdf';D27='27_REGLES_diagnostic_convoyeurs.pdf';D28='28_RAPPORT_intervention_RI-2026-047.pdf'
Q=[
# id, type, question, réponse, [(doc, marqueur, élément)], piège
('Q01','texte',"Que faire quand la règle R-05 (roulement dégradé) se déclenche sur le banc ?","Contrôler le roulement (bruit, jeu, échauffement) ; les roulements 6303-2Z-C3 / 6203-2Z-C3 ne sont pas regraissables : les remplacer ; rechercher un balourd (R-03) ou un désalignement (R-04) à l'origine.",[(D20,"Les roulements n'étant pas regraissables","§ 6.3")],'revision'),
('Q02','texte',"Combien de temps faut-il attendre avant d'interpréter la température de carcasse après un changement de régime, et pourquoi ?","Environ 10 min : la sonde PT100 de contact posée sur la carcasse suit les changements de régime avec un retard de 8 à 10 minutes (règle R-11).",[(D23,"8 à 10 minutes","§ 3"),(D20,"met 8 à 10 min à suivre","§ 7.2")],''),
('Q03','texte',"Pourquoi les masses d'essai du banc sont-elles plus lourdes que pour équilibrer un rotor de moteur ?","Le disque d'essai est monté sur l'arbre de sortie du réducteur (arbre moteur inaccessible), qui tourne 6,57 fois moins vite : la force produite par une même masse y est environ 43 fois plus faible.",[(D22,"Montage sur l'arbre de sortie","§ 6, NOTE")],''),
('Q04','texte',"Quelle classe de l'ISO 10816-1 s'applique au motoréducteur DR63M4 et pourquoi ?","La classe I (petites machines jusqu'à 15 kW), car le moteur DR63M4 fait 0,25 kW.",[(D20,"Classe de machine","§ 4")],''),
('Q05','texte',"Dans le rapport de fiabilité, qu'est-ce qui distingue une panne d'un incident ?","Une panne est un incident confirmé du registre REG-INC-01 sur un convoyeur, avec arrêt ; les essais du banc et les fausses alertes n'en sont pas.",[(D25,"Une panne est un incident confirmé","§ 1")],''),
('Q06','texte',"Quelle était la cause de l'incident INC-2026-009 et qu'a-t-on fait ?","Phase manquante : écrou desserré sur la plaque à bornes de MR-L1-03 ; consignation, resserrage à 1,6 N·m, contrôle des trois phases et des fusibles (40 min d'arrêt).",[(D21,"Phase manquante : écrou","fiche INC-2026-009")],''),
('Q07','texte',"Comment installer la pince de courant SEN0287 sur le banc ?","Sur un seul conducteur de phase (L1), dans l'armoire, moteur consigné ; sur un câble multiconducteur la mesure est nulle.",[(D23,"La pince SEN0287 s'installe","§ 4, ATTENTION")],''),
('Q08','texte',"Que faire quand la règle R-12 (anomalie sans cause identifiée) se déclenche ?","Aucune cause n'est proposée : transmettre au responsable méthodes, vérifier un changement de produit, de charge ou de référence ; si un balourd faible est suspecté, faire un essai selon MO-BAL-01.",[(D20,"transmettre au responsable méthodes","§ 7.3")],''),
('Q09','texte',"Qu'est-ce qui a changé entre la révision A et la révision B de la note NT-DIAG-01 ?","Rév. B (18/12/2026) : R-02 alerte relative de 0,60 à 0,45 mm/s ; R-03 part 1X min de 0,5 à 0,6 ; R-06 hausse de courant de 20 à 15 % ; R-09 saut de 0,7 à 0,5 mm/s ; R-12 score de 0,85 à 0,80 ; références mises à jour.",[(D20,"p=1","historique des révisions")],'revision'),
('Q10','tableau',"Quel est le seuil d'alerte relative R-02 en vigueur pour le banc d'essai ?","vib_max ≥ ref_vib + 0,45 mm/s (ou ≥ 2,25 mm/s), NT-DIAG-01 Rév. B. Pièges : 0,60 mm/s dans la Rév. A annulée, 0,50 mm/s pour les convoyeurs (NT-DIAG-02).",[(D20,"Conditions de la règle R-02","tableau R-02")],'revision+distracteur'),
('Q11','tableau',"Quelle est la tolérance sur l'effort d'arrachement du rabat collé ?","≥ 18 N (cible 25 N), contrôle critique, 5 cartons par lot, dynamomètre à crochet 0-50 N.",[(D24,"Effort d'arrachement du rabat","tableau 1")],''),
('Q12','tableau',"Le banc vibre à 3,2 mm/s RMS. Dans quelle zone est-il et que faut-il faire ?","Zone C (1,8 à 4,5 mm/s), insatisfaisant : fonctionnement limité, planifier une intervention et rechercher la cause (R-03 à R-09).",[(D20,"Zones de sévérité vibratoire, classe I","tableau 4")],''),
('Q13','tableau',"Sur quelle broche de l'Arduino est raccordée la pince de courant ?","A1 (entrée analogique 0-3 V).",[(D23,"Affectation des broches","tableau des broches")],''),
('Q14','tableau',"Quel est le courant nominal du motoréducteur du banc sous 400 V ?","0,86 A (1,49 A sous 230 V).",[(D23,"Caractéristiques du motoréducteur (plaque","tableau 1")],''),
('Q15','tableau',"Quelle masse d'essai correspond au niveau 2 de balourd et quel effet est attendu ?","25 g à 50 mm (1 250 g·mm, environ 0,58 N à 205 tr/min) : R-02 et R-03, zone C (essai INC-2026-010).",[(D22,"Niveaux de balourd d'essai","tableau des niveaux")],''),
('Q16','tableau',"Quel est le MTBF du convoyeur MR-L1-01 de septembre à novembre 2026 ?","528 h (2 pannes, 260 min d'arrêt, MTTR 130 min).",[(D25,"Indicateurs par motoréducteur","tableau par équipement")],''),
('Q17','tableau',"Quels incidents du registre sont classés en gravité 3 ?","INC-2026-008, INC-2026-009 et INC-2026-017 (récapitulatif étalé sur deux pages, en-tête non répété).",[(D21,"Vibration radiale en hausse progressive sur 2 jours","récapitulatif, page 1"),(D21,"Vibration radiale élevée depuis 10 jours","récapitulatif, page 2")],'tableau_2_pages'),
('Q18','tableau',"Quel seuil de hausse de courant déclenche la règle de surcharge R-06 sur les convoyeurs ?","r_i ≥ 18 % (NT-DIAG-02). Piège : 15 % pour le banc (NT-DIAG-01 Rév. B).",[(D27,"Conditions de la règle R-06","tableau R-06")],'distracteur'),
('Q19','figure',"Avant l'intervention de l'incident INC-2026-001, à quelle fréquence se trouvait le pic dominant du spectre ?","Vers 3,4 Hz, soit 1X de l'arbre de sortie (plateau d'entraînement déséquilibré).",[(D21,"Spectre de vitesse vibratoire avant et après intervention, INC-2026-001","figure")],'figure_seule'),
('Q20','figure',"Quel est le pic dominant du spectre de l'incident INC-2026-006 et qu'indique-t-il ?","Vers 22,5 Hz, 1X du moteur : balourd côté moteur (pale du ventilateur cassée).",[(D21,"Spectre de vitesse vibratoire avant et après intervention, INC-2026-006","figure")],'figure_seule'),
('Q21','figure',"Quelle raie domine le spectre de l'incident INC-2026-003 ?","La raie à 45 Hz (2X moteur), signature du désalignement.",[(D21,"Spectre de vitesse vibratoire avant et après intervention, INC-2026-003","figure")],'figure_seule'),
('Q22','figure',"Lors de l'incident INC-2026-016, à quelle température est revenue la carcasse après le nettoyage ?","Environ 43 °C (contre 58 °C avant), lu sur la courbe.",[(D21,"pendant l'incident INC-2026-016","figure")],'figure_seule'),
('Q23','figure',"À quelle heure le courant de MR-L1-03 a-t-il chuté lors de l'incident INC-2026-009 ?","Vers 07:46 (la fiche est ouverte à 07:50).",[(D21,"pendant l'incident INC-2026-009","figure")],'figure_seule'),
('Q24','figure',"Sur la carte X̄-R de l'effort d'arrachement, quel est le premier lot hors des limites de contrôle ?","Le lot L-2609-07 (sous la LCI), puis L-2609-08.",[(D24,"effort d’arrachement du rabat, lots du 17/08","figure 1")],'figure_seule'),
('Q25','figure',"Quelle a été la cause d'arrêt la plus fréquente de la ligne L1 en novembre 2026 ?","Le bourrage de cartons (18 arrêts).",[(D25,"Pareto des causes","figure Pareto")],'figure_seule'),
('Q26','figure',"Quelle cause a coûté le plus de temps d'arrêt à la ligne L1 en novembre 2026 ?","Le changement de format et les réglages (environ 32 % du temps d'arrêt, 210 min), alors que le bourrage est la cause la plus fréquente.",[(D25,"Répartition du temps d'arrêt","figure camembert")],'figure_seule'),
('Q27','figure',"Quel mois de juin à novembre 2026 a eu la plus faible disponibilité de la ligne L1 ?","Août (environ 96,4 %).",[(D25,"Disponibilité mensuelle de la ligne L1","figure disponibilité")],'figure_seule'),
('Q28','multi_docs',"La correction du balourd de l'incident INC-2026-015 respecte-t-elle le mode opératoire MO-BAL-01 ?","Oui : méthode des quatre lancers (RI-2026-047), masse de correction 9,9 g placée à φ + 180° = 320° ; vibration après correction en zone B et ≤ référence + 0,15 mm/s. Écart à signaler : 0,88 mm/s dans le registre, 0,93 mm/s dans le rapport scanné.",[(D21,"Balourd : poulie remontée","fiche INC-2026-015"),(D28,"p=1","rapport scanné, relevés"),(D28,"p=2","rapport scanné, contrôle final"),(D22,"Critères d'acceptation après correction","§ 8.3")],'multi_docs+scan+contradiction'),
('Q29','multi_docs',"L'essai de balourd INC-2026-012 a-t-il respecté les consignes de sécurité ?","Oui : vibration de 4,9 mm/s, zone D ; MO-BAL-01 impose l'arrêt dès la zone D et de ne pas reconduire le niveau ; la fiche indique arrêt immédiat, retrait de la masse et niveau 3 retiré du plan d'essai.",[(D21,"Balourd d'essai volontaire (MO-BAL-01, niveau 3)","fiche INC-2026-012"),(D22,"Ne pas reconduire un niveau","§ 4")],'multi_docs'),
('Q30','multi_docs',"La dérive de qualité des cartons de septembre était-elle visible avant l'arrêt du convoyeur de fermeture ?","Oui : la carte X̄-R sort des limites dès le lot L-2609-07 (07/09), la veille de l'incident INC-2026-001 (balourd du plateau, 08/09) ; après nettoyage l'effort revient à la normale.",[(D24,"effort d’arrachement du rabat, lots du 17/08","figure 1"),(D21,"Balourd par encrassement","fiche INC-2026-001")],'multi_docs+figure'),
('Q31','sans_reponse',"Quel est le coût d'une heure d'arrêt de la ligne L1 ?","Abstention : aucun coût dans la documentation.",[],'abstention'),
('Q32','sans_reponse',"Quelle est la référence du ventilateur de rechange du moteur DR63M4 ?","Abstention : la référence du ventilateur n'est pas dans la documentation.",[],'abstention'),
]
rows=[]
for q in Q:
    src=[]
    for doc,mk,el in q[4]:
        if mk=='p=0':
            mk="Balourd : poulie remontée"
        src.append(f"{doc}:{page(doc,mk)}")
    rows.append([q[0],q[1],q[2],q[3],'|'.join(src),' ; '.join(f"{d.split('_')[0]} {e}" for d,_,e in q[4]),q[5],'oui' if q[1]=='sans_reponse' else 'non'])
out = ICI.parents[1] / "rag" / "eval" / "questions_test_v2.csv"
with open(out,'w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow(['id','type','question','reponse_attendue','sources_attendues(doc:page_pdf|...)','element','piege','abstention_attendue']); w.writerows(rows)
for r in rows: print(r[0],r[4],r[6])
