"""Chargement du référentiel unique (donnees/referentiel.yaml) et calcul des valeurs dérivées.

Tout ce que citent les documents internes passe par charger() : valeurs saisies dans le YAML et
valeurs calculées ici (méthode des quatre lancers, carte de contrôle, indicateurs de fiabilité).
Les textes (gabarits .md) et les figures (figures.py) lisent le même dictionnaire, donc un document
ne peut pas contredire un autre.
"""
from __future__ import annotations

import cmath
import csv
import math
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

ICI = Path(__file__).resolve().parent
YAML = ICI / "donnees" / "referentiel.yaml"
KNOWLEDGE = ICI.parent.parent
CSV_INCIDENTS = KNOWLEDGE / "incidents" / "registre_incidents.csv"

LIBELLE_REGLE = {"R-01": "Zone de sévérité", "R-02": "Alerte relative", "R-03": "Balourd",
                 "R-04": "Désalignement", "R-05": "Roulement", "R-06": "Surcharge",
                 "R-07": "Refroidissement insuffisant", "R-08": "Défaut d'alimentation",
                 "R-09": "Desserrage", "R-10": "Données invalides", "R-11": "Régime transitoire",
                 "R-12": "Anomalie sans cause identifiée"}
REGIME = {"a_vide": "À vide", "en_charge": "En charge", "transitoire": "Transitoire"}
CHAMPS_CSV = ["id", "date", "equipement", "regime", "duree_regime_min", "symptomes", "vib_rad", "vib_ax",
              "ref_vib", "ratio_1x", "ratio_2x", "saut_vib", "i_rms", "ref_i", "t_carc", "ref_t", "dt_10min",
              "score_anomalie", "vib_min_axes", "acc_max_g", "pleine_echelle_g", "trou_horodatage", "zone_iso",
              "regles_declenchees", "cause_retenue", "statut", "action", "duree_arret_min", "vib_apres",
              "impact_qualite"]


# ------------------------------------------------------------------------------------------------
# Mise en forme française
# ------------------------------------------------------------------------------------------------
def fr(v, d: int | None = None) -> str:
    """Nombre au format français : virgule décimale, espace insécable fine pour les milliers."""
    if v is None or v == "":
        return "—"
    if isinstance(v, str):
        return v
    if d is None:
        d = 0 if float(v).is_integer() else len(repr(float(v)).split(".")[1])
    s = f"{v:,.{d}f}".replace(",", "\u202f").replace(".", ",")
    return s


def pct(v, d: int = 0) -> str:
    return fr(100 * v, d) + " %"


def date_fr(iso: str) -> str:
    y, m, j = iso.split("-")
    return f"{j}/{m}/{y}"


# ------------------------------------------------------------------------------------------------
# Méthode des quatre lancers (MO-BAL-01 § 8.2)
# ------------------------------------------------------------------------------------------------
def quatre_lancers(v0: float, angle_reel_deg: float, masse_essai_g: float, effet_essai: float,
                   rayon_mm: float, **_) -> dict:
    """Simule les lancers 1 à 3 à partir du balourd réel, puis applique les formules de la procédure."""
    a0 = cmath.rect(v0, math.radians(angle_reel_deg))
    angles = (0, 120, 240)
    v = [abs(a0 + cmath.rect(effet_essai, math.radians(t))) for t in angles]
    v = [round(x, 2) for x in v]
    t2 = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) / 3 - v0 ** 2
    t = math.sqrt(t2)
    somme = sum(x ** 2 * cmath.rect(1, math.radians(a)) for x, a in zip(v, angles))
    phi = math.degrees(cmath.phase(somme)) % 360
    mc = masse_essai_g * v0 / t
    corr = (phi + 180) % 360
    # Répartition sur les deux trous voisins (pas de 30°)
    bas = int(corr // 30) * 30
    haut = (bas + 30) % 360
    frac = (corr - bas) / 30
    m_bas, m_haut = mc * (1 - frac), mc * frac
    return {"v0": v0, "v1": v[0], "v2": v[1], "v3": v[2], "t": round(t, 2), "phi": round(phi),
            "mc": round(mc, 1), "angle_corr": round(corr), "trou_bas": bas, "trou_haut": haut,
            "m_bas": round(m_bas, 1), "m_haut": round(m_haut, 1), "masse_essai_g": masse_essai_g,
            "rayon_mm": rayon_mm, "u_corr": round(mc * rayon_mm)}


# ------------------------------------------------------------------------------------------------
# Carte de contrôle X-barre / R (GCQ-L1-01)
# ------------------------------------------------------------------------------------------------
A2, D3, D4, d2 = 0.577, 0.0, 2.114, 2.326          # constantes pour n = 5


def jours_ouvres(debut: str, n: int) -> list[date]:
    d = date.fromisoformat(debut)
    out = []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def carte_controle(spc: dict) -> dict:
    rng = np.random.default_rng(spc["seed"])
    jours = jours_ouvres(spc["premier_jour"], spc["nb_lots"])
    lots = [f"L-{d:%y%m}-{d:%d}" for d in jours]
    n = spc["taille_sous_groupe"]
    mesures = []
    for lot in lots:
        m = rng.normal(spc["moyenne"], spc["sigma"], n)
        if lot in spc["decalages"]:
            m = m - m.mean() + spc["moyenne"] + spc["decalages"][lot]
        mesures.append(m)
    base = np.array(mesures[: spc["nb_lots_base"]])
    xbar_bar = base.mean(axis=1).mean()
    r_bar = np.ptp(base, axis=1).mean()
    lim = {"lc": xbar_bar, "lcs": xbar_bar + A2 * r_bar, "lci": xbar_bar - A2 * r_bar,
           "r_lc": r_bar, "r_lcs": D4 * r_bar, "r_lci": D3 * r_bar}
    xbar = [float(m.mean()) for m in mesures]
    # Premiers lots qui déclenchent chaque règle de réaction (réponses lues sur la figure)
    signaux = {}
    for i, x in enumerate(xbar):
        if "hors_limites" not in signaux and not lim["lci"] <= x <= lim["lcs"]:
            signaux["hors_limites"] = lots[i]
        if "meme_cote_7" not in signaux and i >= 6:
            cote = [v < lim["lc"] for v in xbar[i - 6:i + 1]]
            if all(cote) or not any(cote):
                signaux["meme_cote_7"] = lots[i]
        if "tendance_6" not in signaux and i >= 5:
            w = xbar[i - 5:i + 1]
            if all(a > b for a, b in zip(w, w[1:])) or all(a < b for a, b in zip(w, w[1:])):
                signaux["tendance_6"] = lots[i]
    sigma_est = r_bar / d2
    lsi = 18.0
    return {"lots": lots, "jours": jours, "mesures": [list(map(float, m)) for m in mesures], "xbar": xbar,
            "r": [float(np.ptp(m)) for m in mesures], "lim": lim, "sigma_est": sigma_est,
            "cpk": (xbar_bar - lsi) / (3 * sigma_est), "lsi": lsi, "signaux": signaux,
            "nb_base": spc["nb_lots_base"]}


# ------------------------------------------------------------------------------------------------
# Fiabilité (RAP-FIA-2026-11)
# ------------------------------------------------------------------------------------------------
MOIS = {9: "septembre", 10: "octobre", 11: "novembre", 12: "décembre"}


def est_panne(inc: dict) -> bool:
    """Panne d'un motoréducteur de la ligne jusqu'au 30/11 : cause vérifiée, ni essai ni fausse alerte, avec arrêt."""
    return (inc["equipement"].startswith("MR-L1") and inc["statut"] == "confirmé"
            and inc["duree_arret_min"] > 0 and inc["date"] <= "2026-11-30")


def fiabilite(r: dict) -> dict:
    fia = r["fiabilite"]
    mensuel = [dict(m) for m in fia["mensuel"]]
    for m in mensuel:
        if m["pannes"] is None:
            num = [k for k, v in MOIS.items() if v == m["mois"]][0]
            pannes = [i for i in r["incidents"] if est_panne(i) and int(i["date"][5:7]) == num]
            m["pannes"] = len(pannes)
            m["arret_min"] = sum(i["duree_arret_min"] for i in pannes)
            m["incidents"] = [i["id"] for i in pannes]
    arrets = [dict(a) for a in fia["arrets_novembre"]]
    nov = next(m for m in mensuel if m["mois"] == "novembre")
    for a in arrets:
        if a["nombre"] is None:
            a["nombre"], a["duree_min"] = nov["pannes"], nov["arret_min"]
    nov["arret_ligne_min"] = sum(a["duree_min"] for a in arrets)
    n_eq = fia["equipements_ligne"]
    for m in mensuel:
        h = m["heures_ouverture"]
        m["mtbf_h"] = h * n_eq / m["pannes"] if m["pannes"] else None
        m["mttr_min"] = m["arret_min"] / m["pannes"] if m["pannes"] else None
        m["dispo_ligne"] = 1 - m["arret_ligne_min"] / (h * 60)
        m["dispo_mr"] = 1 - m["arret_min"] / (h * 60 * n_eq)
    # Dates des arrêts de novembre (pour l'histogramme hebdomadaire), tirées une fois pour toutes
    rng = np.random.default_rng(fia["seed_dates"])
    jours = [d for d in jours_ouvres("2026-11-02", 21) if d.month == 11]
    dates = []
    for a in arrets:
        if a["cause"].startswith("Motoréducteurs"):
            dates += [date.fromisoformat(i["date"]) for i in r["incidents"]
                      if est_panne(i) and i["date"].startswith("2026-11")]
        else:
            dates += list(rng.choice(jours, size=a["nombre"]))
    semaines = {}
    for d in dates:
        semaines[d.isocalendar()[1]] = semaines.get(d.isocalendar()[1], 0) + 1
    par_equipement = {}
    for i in r["incidents"]:
        if est_panne(i):
            e = par_equipement.setdefault(i["equipement"], {"pannes": 0, "arret_min": 0})
            e["pannes"] += 1
            e["arret_min"] += i["duree_arret_min"]
    h_sep_nov = sum(m["heures_ouverture"] for m in mensuel[3:])
    for e in par_equipement.values():
        e["mtbf_h"] = h_sep_nov / e["pannes"]
        e["mttr_min"] = e["arret_min"] / e["pannes"]
        e["dispo"] = 1 - e["arret_min"] / (h_sep_nov * 60)
    return {"mensuel": mensuel, "arrets": sorted(arrets, key=lambda a: -a["nombre"]), "semaines": semaines,
            "par_equipement": dict(sorted(par_equipement.items())), "nov": nov, "oct": mensuel[4],
            "h_sep_nov": h_sep_nov}


# ------------------------------------------------------------------------------------------------
# Vérification : chaque incident déclenche les règles annoncées avec le jeu de seuils de sa note
# ------------------------------------------------------------------------------------------------
def evaluer(inc: dict, s: dict, zones: list) -> tuple[str | None, list[str]]:
    g = lambda k: inc.get(k)
    vib_max = max(g("vib_rad"), g("vib_ax"))
    if (g("trou_horodatage") or (g("vib_min_axes") < 0.02 and g("i_rms") >= 0.2)
            or g("acc_max_g") >= 0.98 * g("pleine_echelle_g") or not -10 <= g("t_carc") <= 150):
        return None, ["R-10"]
    act = []
    trans = g("regime") == "transitoire" or g("duree_regime_min") < 10
    if trans:
        act.append("R-11")
    zone = next(z["zone"] for z in zones if z["max"] is None or vib_max < z["max"])
    d_vib = g("vib_rad") - g("ref_vib")
    r_i = (g("i_rms") - g("ref_i")) / g("ref_i")
    d_t = g("t_carc") - g("ref_t")
    ax_rad = g("vib_ax") / g("vib_rad")
    r02 = not trans and vib_max >= min(g("ref_vib") + s["alerte_relative_mm_s"], s["alerte_plafond_mm_s"])
    if r02:
        act.append("R-02")
    r1, r2 = g("ratio_1x"), g("ratio_2x")
    regles = {
        "R-03": r02 and ax_rad < s["r03_ax_rad_max"] and abs(r_i) < s["r03_ri_max"] and g("dt_10min") < s["r03_dt_max"]
        and (r1 is None or r1 >= s["r03_ratio1x_min"]),
        "R-04": r02 and (ax_rad >= s["r04_ax_rad_min"] or (r2 is not None and r2 >= s["r04_ratio2x_min"])),
        "R-05": not trans and d_t >= s["r05_dt_min"] and d_vib >= s["r05_dvib_min"] and r_i < s["r05_ri_max"],
        "R-06": not trans and g("regime") == "en_charge" and r_i >= s["r06_ri_min"] and d_t >= s["r06_dt_min"] and d_vib < 0.45,
        "R-07": not trans and d_t >= s["r07_dt_min"] and abs(r_i) < s["r07_ri_max"] and d_vib < s["r07_dvib_max"],
        "R-08": not trans and (r_i >= s["r08_ri_min"] or (g("i_rms") < s["r08_i_min_a"] and g("vib_rad") >= 0.3)),
        "R-09": r02 and g("saut_vib") >= s["r09_saut_min"],
    }
    causes = [k for k, v in regles.items() if v]
    act += causes
    if not causes and not trans and g("score_anomalie") >= s["r12_score_min"]:
        act.append("R-12")
    return zone, act


def verifier(r: dict) -> list[str]:
    ecarts = []
    for inc in r["incidents"]:
        jeux = ["banc_B", "banc_A"] if inc["equipement"].startswith("BANC") else ["conv_A"]
        attendu = set(inc["regles_declenchees"].split("+"))
        for j in jeux:
            zone, act = evaluer(inc, r["regles_jeux"][j], r["zones_iso_classe_I"])
            if set(act) != attendu or (zone or None) != (inc["zone_iso"] or None):
                ecarts.append(f"{inc['id']} ({j}) : attendu {sorted(attendu)} zone {inc['zone_iso']}, "
                              f"obtenu {sorted(act)} zone {zone}")
    return ecarts


def verifier_yaml_regles(r: dict) -> list[str]:
    """Les seuils de rules/regles_diagnostic.yaml (lu par regles.py) doivent être ceux de NT-DIAG-01 Rév. B."""
    y = yaml.safe_load((KNOWLEDGE / "rules" / "regles_diagnostic.yaml").read_text(encoding="utf-8"))
    s = r["regles_jeux"]["banc_B"]
    cond = {x["id"]: x["condition"] for x in y["regles"]}
    attendu = {
        "constantes.alerte_relative_mm_s": (y["constantes"]["alerte_relative_mm_s"], s["alerte_relative_mm_s"]),
        "constantes.alerte_plafond_mm_s": (y["constantes"]["alerte_plafond_mm_s"], s["alerte_plafond_mm_s"]),
        "constantes.seuil_anomalie": (y["constantes"]["seuil_anomalie"], s["r12_score_min"]),
    }
    ecarts = [f"{k} : YAML {a} ≠ référentiel {b}" for k, (a, b) in attendu.items() if a != b]
    for rid, frag in (("R-03", f"ratio_1x >= {s['r03_ratio1x_min']}"), ("R-06", f"r_i >= {s['r06_ri_min']}"),
                      ("R-09", f"saut_vib >= {s['r09_saut_min']}"), ("R-05", f"d_t >= {s['r05_dt_min']}")):
        if frag not in cond[rid]:
            ecarts.append(f"{rid} : « {frag} » absent de la condition YAML")
    return ecarts


def exporter_csv(r: dict) -> None:
    """Exporte le registre au format lu par rules/regles.py."""
    with CSV_INCIDENTS.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(CHAMPS_CSV)
        for inc in r["incidents"]:
            row = []
            for k in CHAMPS_CSV:
                v = inc.get(k)
                if v is None:
                    v = ""
                elif isinstance(v, bool):
                    v = "vrai" if v else "faux"
                elif isinstance(v, float) and v.is_integer():
                    v = int(v)
                row.append(v)
            w.writerow(row)


# ------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def charger() -> dict:
    r = yaml.safe_load(YAML.read_text(encoding="utf-8"))
    r["personnes_par_cle"] = r["personnes"]
    for inc in r["incidents"]:
        inc["date_fr"] = date_fr(inc["date"])
        inc["regles"] = inc["regles_declenchees"].split("+")
        inc["libelle"] = " + ".join(LIBELLE_REGLE[x] for x in inc["regles"] if x in LIBELLE_REGLE
                                    and x not in ("R-02",)) or LIBELLE_REGLE[inc["regles"][0]]
        inc["regime_fr"] = REGIME[inc["regime"]]
        inc["note"] = "NT-DIAG-01" if inc["equipement"].startswith("BANC") else "NT-DIAG-02"
        inc["intervenant_nom"] = r["personnes"][inc["intervenant"]]["nom"]
        inc["d_vib"] = inc["vib_rad"] - inc["ref_vib"]
        inc["r_i"] = (inc["i_rms"] - inc["ref_i"]) / inc["ref_i"]
        inc["d_t"] = inc["t_carc"] - inc["ref_t"]
    eq = r["equilibrage"]
    eq["calc_exemple"] = quatre_lancers(**eq["exemple"])
    eq["calc_ri"] = quatre_lancers(**eq["rapport_ri"])
    w = 2 * math.pi * r["moteur"]["vitesse_sortie_tr_min"] / 60
    wm = 2 * math.pi * r["moteur"]["vitesse_tr_min"] / 60
    eq["omega_sortie"] = w
    for n in eq["niveaux"]:
        n["u"] = n["masse_g"] * eq["disque"]["rayon_mm"]
        n["force_sortie_n"] = n["masse_g"] / 1000 * eq["disque"]["rayon_mm"] / 1000 * w ** 2
        n["force_moteur_n"] = n["masse_g"] / 1000 * eq["disque"]["rayon_mm"] / 1000 * wm ** 2
    # Balourd résiduel admissible G6.3 pour le disque d'essai à la vitesse de sortie
    eq["e_per_mm"] = 6.3 / w
    eq["u_per_gmm"] = eq["disque"]["masse_kg"] * 1000 * eq["e_per_mm"]
    r["spc"] = carte_controle(r["qualite"]["spc"])
    r["fia"] = fiabilite(r)
    r["inc"] = {i["id"]: i for i in r["incidents"]}
    return r


if __name__ == "__main__":
    ref = charger()
    e = verifier(ref) + verifier_yaml_regles(ref)
    print("\n".join(e) or "Règles : 18/18 incidents cohérents (banc Rév. A et B, convoyeurs).")
    print("Quatre lancers (exemple) :", ref["equilibrage"]["calc_exemple"])
    print("Quatre lancers (RI) :", ref["equilibrage"]["calc_ri"])
    s = ref["spc"]
    print("SPC :", s["signaux"], {k: round(v, 2) for k, v in s["lim"].items()}, "Cpk", round(s["cpk"], 2),
          [(l, round(x, 1)) for l, x in zip(s["lots"], s["xbar"])])
    f = ref["fia"]
    print("Fiabilité :", [(m["mois"], m["pannes"], m["arret_min"], m["mtbf_h"], round(m["dispo_ligne"], 4)) for m in f["mensuel"]])
    print(f["semaines"], f["par_equipement"])
    print([(n["niveau"], round(n["force_sortie_n"], 3), round(n["force_moteur_n"], 2)) for n in ref["equilibrage"]["niveaux"]],
          ref["equilibrage"]["u_per_gmm"])
