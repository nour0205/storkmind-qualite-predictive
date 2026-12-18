"""Génère 21_REGISTRE_incidents_DR63.md (registre REG-INC-01) à partir de incidents/registre_incidents.csv.

Appelé par build_pdf.py. À la main :
    python gen_incidents_md.py ../../incidents/registre_incidents.csv 21_REGISTRE_incidents_DR63.md
Le CSV est la source de vérité : on ajoute ou corrige un incident dans le CSV, puis on régénère.
"""
import csv
import sys

REGIME = {"a_vide": "À vide", "en_charge": "En charge", "transitoire": "Transitoire"}
LIBELLE = {"R-03": "Balourd", "R-04": "Désalignement", "R-05": "Roulement", "R-06": "Surcharge",
           "R-07": "Refroidissement insuffisant", "R-08": "Défaut d'alimentation", "R-09": "Desserrage",
           "R-10": "Données invalides", "R-11": "Régime transitoire", "R-12": "Anomalie sans cause identifiée"}


def num(v: str) -> str:
    return v.replace(".", ",") if v else "—"


def date_fr(d: str) -> str:
    y, m, j = d.split("-")
    return f"{j}/{m}/{y}"


def libelle(regles: str) -> str:
    ids = regles.split("+")
    return " + ".join(LIBELLE[r] for r in ids if r in LIBELLE)


def main(src: str, dst: str) -> None:
    with open(src, encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    out = [f"""---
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
  - [A, 16/12/2026, "Création. Incidents INC-2026-001 à INC-2026-{len(rows):03d}.", Équipe projet]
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
|---|---|---|---|---|---|"""]
    for r in rows:
        out.append(f"| {r['id']} | {date_fr(r['date'])} | {r['equipement']} | {r['regles_declenchees'].replace('+', ', ')} "
                   f"| {r['cause_retenue']} | {r['statut'].capitalize()} |")
    out.append("\n## 6. Fiches d'incident\n")
    for r in rows:
        zone = r["zone_iso"] or "Non calculée (données invalides)"
        out.append(f"""### {r['id']} — {r['equipement']} — {libelle(r['regles_declenchees'])}

| Champ | Valeur |
|---|---|
| Date | {date_fr(r['date'])} |
| Équipement | {r['equipement']} |
| Régime | {REGIME[r['regime']]}, depuis {r['duree_regime_min']} min |
| Symptômes | {r['symptomes']} |
| Vibration radiale / axiale | {num(r['vib_rad'])} / {num(r['vib_ax'])} mm/s RMS (référence {num(r['ref_vib'])}) |
| Part 1X / 2X | {num(r['ratio_1x'])} / {num(r['ratio_2x'])} |
| Saut entre deux mesures | {num(r['saut_vib'])} mm/s |
| Courant | {num(r['i_rms'])} A (référence {num(r['ref_i'])}) |
| Température de carcasse | {num(r['t_carc'])} °C (référence {num(r['ref_t'])}), pente {num(r['dt_10min'])} °C/10 min |
| Score d'anomalie | {num(r['score_anomalie'])} |
| Zone | {zone} |
| Règles déclenchées | {r['regles_declenchees'].replace('+', ', ')} |
| Cause retenue | {r['cause_retenue']} |
| Statut | {r['statut'].capitalize()} |
| Actions | {r['action']} |
| Durée d'arrêt | {r['duree_arret_min']} min |
| Vibration après intervention | {num(r['vib_apres'])} mm/s RMS |
| Conséquence qualité | {r['impact_qualite']} |
""")
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
