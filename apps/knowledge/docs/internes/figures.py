"""Figures des documents internes, générées depuis le référentiel (referentiel.py) et le simulateur.

Chaque fonction fig_<nom>(r, out) écrit un PNG. Les courbes temporelles reprennent la forme des
signaux de apps/simulation (moteur DR63M4 défini avec les valeurs du référentiel), recalée sur les
valeurs du registre ; les spectres utilisent les raies de la chaîne du banc (1X sortie, 1X et 2X
moteur) avec des amplitudes tirées des parts 1X / 2X du registre.

Usage : python figures.py            # toutes les figures dans ../private/_figures/
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge  # noqa: E402

from referentiel import charger, fr  # noqa: E402

ICI = Path(__file__).resolve().parent
OUT = ICI.parent / "private" / "_figures"
SIMU = ICI.parents[2] / "simulation"

BLEU, ORANGE, ROUGE, VERT, GRIS = "#0b3a5b", "#e07b00", "#c62828", "#2e7d32", "#777777"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.3, "figure.dpi": 100, "savefig.dpi": 170,
                     "axes.formatter.use_locale": False})


def virgule(ax, axes="xy"):
    """Décimales à la française sur les graduations."""
    from matplotlib.ticker import FuncFormatter
    f = FuncFormatter(lambda v, _: fr(round(v, 3)))
    if "x" in axes:
        ax.xaxis.set_major_formatter(f)
    if "y" in axes:
        ax.yaxis.set_major_formatter(f)


def sauver(fig, nom):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{nom}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# Simulateur
# ------------------------------------------------------------------------------------------------
def simuler(r, defaut="normal", seed=3):
    sys.path.insert(0, str(SIMU))
    from generate_measurements import generate_measurements
    from motor_profiles import MotorProfile
    m = r["moteur"]
    prof = MotorProfile("dr63m4", m["puissance_kw"] * 1000, m["frequence_hz"], 4, m["vitesse_tr_min"],
                        m["courant_400v_a"], False, 0.3, 1.0)
    df, lab = generate_measurements(prof, defaut, seed=seed)
    return df.join(lab.drop(columns="time_s"))


def recaler(y, base_src, base_dst, haut_src, haut_dst):
    return base_dst + (np.asarray(y) - base_src) * (haut_dst - base_dst) / (haut_src - base_src)


# ------------------------------------------------------------------------------------------------
# Spectres
# ------------------------------------------------------------------------------------------------
def spectre(r, vib, ratio_1x, ratio_2x, pic="sortie", seed=0):
    """Spectre de vitesse (mm/s RMS par raie, 0-50 Hz) dont l'énergie totale vaut vib²."""
    m = r["moteur"]
    f = np.linspace(0, 50, 1001)
    rng = np.random.default_rng(seed)
    raies = {m["frequence_1x_sortie_hz"]: 0.0, m["frequence_1x_moteur_hz"]: 0.0, m["frequence_2x_moteur_hz"]: 0.0,
             2 * m["frequence_1x_sortie_hz"]: 0.0}
    r1 = ratio_1x if ratio_1x is not None else 0.3
    r2 = ratio_2x if ratio_2x is not None else 0.05
    cle = {"sortie": m["frequence_1x_sortie_hz"], "moteur": m["frequence_1x_moteur_hz"],
           "2x": m["frequence_2x_moteur_hz"]}[pic]
    raies[cle] = r1 if pic != "2x" else r2
    reste = 1 - raies[cle]
    if pic == "2x":
        raies[m["frequence_1x_moteur_hz"]] = r1
        reste -= r1
    else:
        raies[m["frequence_2x_moteur_hz"]] = r2
        reste -= r2
    autres = [k for k, v in raies.items() if v == 0.0]
    for k, p in zip(autres, (0.45, 0.25, 0.1)):
        raies[k] = reste * p
    fond = reste * 0.2
    amp = np.zeros_like(f)
    for fr_, p in raies.items():
        amp += np.sqrt(p) * vib * np.exp(-0.5 * ((f - fr_) / 0.12) ** 2)
    amp += np.sqrt(fond) * vib * 0.05 * np.abs(rng.normal(1, 0.5, f.size)) * np.exp(-f / 30)
    return f, amp, raies


def fig_spectre_inc(r, inc, out):
    f, a, _ = spectre(r, inc["vib_rad"], inc["ratio_1x"], inc["ratio_2x"], inc["figure"]["pic"], seed=1)
    f2, a2, _ = spectre(r, inc["vib_apres"], 0.3, 0.05, "sortie", seed=2)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 2.8), sharey=True)
    for ax, ff, aa, titre, c in ((ax1, f, a, f"Avant intervention ({inc['date_fr']})", ROUGE),
                                  (ax2, f2, a2, "Après intervention", VERT)):
        ax.plot(ff, aa, color=c, lw=1.1)
        ax.fill_between(ff, aa, color=c, alpha=0.15)
        ax.set_title(titre)
        ax.set_xlabel("Fréquence (Hz)")
        ax.set_xlim(0, 50)
        virgule(ax)
    ax1.set_ylabel("Vitesse (mm/s RMS)")
    ax1.set_ylim(0, max(a.max(), a2.max()) * 1.15)
    fig.suptitle(f"{inc['equipement']} — spectre de vitesse vibratoire radiale, axe X", fontsize=9.5, y=1.02)
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
# NT-DIAG (documents 20, 26, 27)
# ------------------------------------------------------------------------------------------------
def boite(ax, x, y, w, h, txt, couleur="#e3ecf3", bord=BLEU, fs=7.6, forme="round,pad=0.02"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=forme, fc=couleur, ec=bord, lw=1))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, wrap=True)


def fleche(ax, x1, y1, x2, y2, txt=None, dx=0.0, dy=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, color="#333", lw=0.9))
    if txt:
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, txt, fontsize=7, color="#333", ha="center",
                bbox=dict(fc="white", ec="none", pad=0.5))


def fig_arbre_decision(r, out):
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    ax.set_xlim(0, 100), ax.set_ylim(0, 100), ax.axis("off")
    boite(ax, 50, 94, 34, 7, "Nouvelle fenêtre de mesure (10 s)", "#ffffff")
    boite(ax, 50, 81, 34, 7, "Données valides ?", "#fff3e0", ORANGE, forme="round4,pad=0.02")
    boite(ax, 88, 81, 20, 7, "R-10 : aucun diagnostic", "#ffebee", ROUGE)
    boite(ax, 50, 68, 34, 7, "Régime établi depuis ≥ 10 min ?", "#fff3e0", ORANGE)
    boite(ax, 88, 68, 20, 7, "R-11 : température\nnon interprétée", "#ffebee", ROUGE)
    boite(ax, 50, 55, 34, 7, "Vibration au-dessus de l'alerte R-02 ?", "#fff3e0", ORANGE)
    fleche(ax, 50, 90.5, 50, 84.5), fleche(ax, 67, 81, 78, 81, "non", dy=1.2)
    fleche(ax, 50, 77.5, 50, 71.5, "oui", dx=3), fleche(ax, 67, 68, 78, 68, "non", dy=1.2)
    fleche(ax, 50, 64.5, 50, 58.5, "oui", dx=3)
    # Branche vibration
    boite(ax, 22, 40, 30, 8, "Vibration surtout radiale,\n1X dominant ?", "#fff3e0", ORANGE)
    boite(ax, 22, 24, 30, 8, "Axiale élevée ou 2X marqué ?", "#fff3e0", ORANGE)
    boite(ax, 22, 8, 30, 8, "Saut brutal entre\ndeux fenêtres ?", "#fff3e0", ORANGE)
    boite(ax, 49, 40, 14, 7, "R-03\nBalourd", "#e8f5e9", VERT)
    boite(ax, 49, 24, 14, 7, "R-04\nDésalignement", "#e8f5e9", VERT)
    boite(ax, 49, 8, 14, 7, "R-09\nDesserrage", "#e8f5e9", VERT)
    fleche(ax, 40, 55, 22, 44.2, "oui", dx=-3)
    fleche(ax, 22, 36, 22, 28, "non", dx=3), fleche(ax, 22, 20, 22, 12, "non", dx=3)
    fleche(ax, 37, 40, 42, 40), fleche(ax, 37, 24, 42, 24), fleche(ax, 37, 8, 42, 8)
    # Branche courant / température
    boite(ax, 78, 40, 30, 8, "Échauffement ≥ seuil ?\nCourant ?", "#fff3e0", ORANGE)
    fleche(ax, 60, 55, 78, 44.2, "non", dx=3)
    boite(ax, 66, 22, 14, 8, "R-06\nSurcharge\n(courant ↑)", "#e8f5e9", VERT, fs=7)
    boite(ax, 82, 22, 14, 8, "R-07\nRefroidiss.\n(courant =)", "#e8f5e9", VERT, fs=7)
    boite(ax, 66, 8, 14, 8, "R-05\nRoulement\n(vib. ↑ lente)", "#e8f5e9", VERT, fs=7)
    boite(ax, 82, 8, 14, 8, "R-08\nAlimentation\n(courant ≈ 0)", "#e8f5e9", VERT, fs=7)
    boite(ax, 96, 22, 7.5, 8, "R-12\nsi score\nélevé", "#eceff1", GRIS, fs=6.5)
    for x, y in ((66, 26), (82, 26), (66, 12), (82, 12)):
        fleche(ax, 78, 36, x, y + 0.3)
    fleche(ax, 93, 40, 96, 26.3)
    sauver(fig, out)


def fig_zones_iso(r, out):
    z = r["zones_iso_classe_I"]
    fig, ax = plt.subplots(figsize=(8.2, 1.9))
    hi = 7.0
    for zz in z:
        x1 = zz["max"] if zz["max"] else hi
        ax.add_patch(Rectangle((zz["min"], 0), x1 - zz["min"], 1, fc=zz["couleur"], ec="white", lw=1.5))
        ax.text((zz["min"] + x1) / 2, 0.5, f"Zone {zz['zone']}\n{zz['etat']}", ha="center", va="center",
                fontsize=8.5, color="white" if zz["zone"] in "AD" else "black", fontweight="bold")
    ax.axvline(r["arret_immediat_mm_s"], color="black", lw=1.6, ls="--")
    ax.text(r["arret_immediat_mm_s"] + 0.05, 1.08, "Arrêt immédiat", fontsize=7.5)
    ax.set_xlim(0, hi), ax.set_ylim(0, 1.3), ax.set_yticks([]), ax.grid(False)
    ax.set_xticks([0, 0.71, 1.8, 2.8, 4.5, 5.6, 7])
    virgule(ax, "x")
    ax.set_xlabel("Vitesse vibratoire efficace globale vib_max (mm/s RMS)")
    ax.spines["left"].set_visible(False)
    sauver(fig, out)


def fig_spectres_types(r, out):
    m = r["moteur"]
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 2.6), sharey=True)
    cas = (("Balourd : 1X dominant", 2.2, 0.75, 0.05, "sortie"),
           ("Désalignement : 2X marqué", 1.6, 0.30, 0.45, "2x"),
           ("Desserrage : 1X, 2X et harmoniques", 1.9, 0.35, 0.25, "sortie"))
    for ax, (t, v, a, b, p) in zip(axs, cas):
        f, amp, _ = spectre(r, v, a, b, p, seed=4)
        if t.startswith("Desserrage"):
            for k in range(2, 6):
                amp += 0.25 * v * np.exp(-0.5 * ((f - k * m["frequence_1x_sortie_hz"]) / 0.12) ** 2)
        ax.plot(f, amp, color=BLEU, lw=1)
        ax.set_title(t, fontsize=8.5)
        ax.set_xlabel("Fréquence (Hz)")
        ax.set_xlim(0, 50)
    axs[0].set_ylabel("mm/s RMS")
    sauver(fig, out)


def fig_surcharge_type(r, out):
    """Signature type d'une surcharge : même modèle que la fiche INC-2026-004 du registre."""
    inc = dict(r["inc"]["INC-2026-004"], figure={"defaut": "surcharge"})
    fig_courbe_inc(r, inc, out)


# ------------------------------------------------------------------------------------------------
# Registre (document 21)
# ------------------------------------------------------------------------------------------------
def heures(debut: str, n_min: float, pas_s: float = 10):
    h, m = map(int, debut.split(":"))
    return np.arange(0, n_min * 60, pas_s) / 60 + h * 60 + m   # minutes depuis minuit


def axe_heures(ax):
    from matplotlib.ticker import FuncFormatter, MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8, steps=[1, 2, 3, 5, 6, 10]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v // 60):02d}:{int(v % 60):02d}"))


def fig_courbe_inc(r, inc, out):
    rng = np.random.default_rng(int(inc["id"][-3:]))
    kind = inc["figure"]["defaut"]
    fig, ax = plt.subplots(figsize=(8.0, 2.7))
    ax2 = ax.twinx()
    ax2.grid(False)
    if kind in ("surcharge", "demarrage"):
        if kind == "surcharge":
            # Bourrage progressif : le courant monte vers i_rms, la température suit avec la constante
            # thermique du simulateur (900 s)
            t = heures("10:40", 60, pas_s=5)
            x = t - t[0]
            i = inc["ref_i"] + (inc["i_rms"] + 0.02 - inc["ref_i"]) * np.clip((x - 8) / 25, 0, 1)
            th = np.full(t.size, inc["ref_t"])
            for k in range(1, t.size):
                cible = inc["ref_t"] + (inc["t_carc"] + 1 - inc["ref_t"]) * ((i[k] / inc["ref_i"]) ** 2 - 1) / ((inc["i_rms"] / inc["ref_i"]) ** 2 - 1)
                th[k] = th[k - 1] + (cible - th[k - 1]) * (1 - np.exp(-5 / 900))
            th = inc["ref_t"] + (th - inc["ref_t"]) * (inc["t_carc"] - inc["ref_t"]) / (th[int(51 * 12)] - inc["ref_t"])
            ax.plot(t, i + rng.normal(0, 0.006, t.size), color=BLEU, lw=1)
            ax2.plot(t, th + rng.normal(0, 0.08, t.size), color=ROUGE, lw=1.3)
        else:
            t = heures("08:08", 16, pas_s=2)
            x = t - t[0]
            i = inc["ref_i"] + 4.0 * inc["ref_i"] * np.exp(-x * 60 / 0.5) + rng.normal(0, 0.01, t.size)
            th = 21 + (inc["ref_t"] - 21) * (1 - np.exp(-x / 9))
            ax.plot(t, np.clip(i, 0, 4.5), color=BLEU, lw=0.8), ax2.plot(t, th, color=ROUGE, lw=1.3)
            ax2.axvline(t[0] + 10, color=GRIS, ls="--", lw=1)
            ax2.text(t[0] + 10.2, th.min() + 1, "10 min de régime", fontsize=7.5, color=GRIS)
    elif kind == "phase":
        t = heures("07:20", 45)
        k = t >= t[0] + 26
        i = np.where(k, inc["i_rms"], inc["ref_i"]) + rng.normal(0, 0.01, t.size)
        th = inc["ref_t"] + np.where(k, (inc["t_carc"] - inc["ref_t"] + 0.6) * (1 - np.exp(-(t - t[0] - 26) / 9)), 0)
        ax.plot(t, i, color=BLEU, lw=1), ax2.plot(t, th + rng.normal(0, 0.05, t.size), color=ROUGE, lw=1.3)
    elif kind == "refroidissement":
        t = heures("09:00", 260, pas_s=60)
        th = inc["ref_t"] + (inc["t_carc"] - inc["ref_t"]) * (1 - np.exp(-(t - t[0]) / 70))
        apres = t >= t[0] + 250
        th = np.where(apres, inc["ref_t"] + 2 + (th[np.argmax(apres) - 1] - inc["ref_t"] - 2)
                      * np.exp(-(t - t[0] - 250) / 3), th)
        i = inc["ref_i"] + (inc["i_rms"] - inc["ref_i"]) * (th - inc["ref_t"]) / (inc["t_carc"] - inc["ref_t"])
        ax.plot(t, i + rng.normal(0, 0.005, t.size), color=BLEU, lw=1)
        ax2.plot(t, th + rng.normal(0, 0.1, t.size), color=ROUGE, lw=1.3)
        ax2.axvline(t[0] + 250, color=GRIS, ls="--", lw=1)
        ax2.text(t[0] + 236, inc["ref_t"] + 3, "Nettoyage", fontsize=7.5, color=GRIS, ha="right")
    ax.set_ylabel("Courant (A)", color=BLEU), ax2.set_ylabel("Température de carcasse (°C)", color=ROUGE)
    ax.set_xlabel(f"Heure ({inc['date_fr']})")
    axe_heures(ax), virgule(ax, "y"), virgule(ax2, "y")
    sauver(fig, out)


def fig_saut_inc(r, inc, out):
    rng = np.random.default_rng(11)
    t = heures("13:50", 60, pas_s=5)
    h, m = map(int, inc["heure"].split(":"))
    k = t >= h * 60 + m
    v = np.where(k, inc["vib_rad"], inc["vib_rad"] - inc["saut_vib"]) + rng.normal(0, 0.04, t.size)
    fig, ax = plt.subplots(figsize=(8.0, 2.5))
    ax.plot(t, v, color=BLEU, lw=1)
    seuil = inc["ref_vib"] + r["regles_jeux"]["conv_A"]["alerte_relative_mm_s"]
    ax.axhline(seuil, color=ORANGE, ls="--", lw=1)
    ax.text(t[1], seuil + 0.05, "Alerte R-02", color=ORANGE, fontsize=7.5)
    ax.set_ylabel("vib_rad (mm/s RMS)"), ax.set_xlabel(f"Heure ({inc['date_fr']})")
    axe_heures(ax), virgule(ax, "y")
    sauver(fig, out)


def fig_tendance_inc(r, inc, out):
    rng = np.random.default_rng(int(inc["id"][-3:]))
    n = inc["figure"]["jours"]
    j = np.arange(n + 1)
    fin = date.fromisoformat(inc["date"])
    jours = [fin - timedelta(days=int(n - x)) for x in j]
    s = (j / n) ** 1.6
    v = inc["ref_vib"] + (inc["vib_rad"] - inc["ref_vib"]) * s + rng.normal(0, 0.03, j.size)
    th = inc["ref_t"] + (inc["t_carc"] - inc["ref_t"]) * np.clip((j / n - 0.3) / 0.7, 0, 1) ** 1.3 + rng.normal(0, 0.3, j.size)
    fig, ax = plt.subplots(figsize=(8.0, 2.6))
    ax.plot(jours, v, "o-", color=BLEU, ms=3, lw=1)
    ax.set_ylabel("vib_rad (mm/s RMS)", color=BLEU)
    ax2 = ax.twinx()
    ax2.plot(jours, th, "s-", color=ROUGE, ms=3, lw=1)
    ax2.set_ylabel("Température (°C)", color=ROUGE), ax2.grid(False)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    ax.set_xlabel("Moyenne journalière en charge")
    virgule(ax, "y"), virgule(ax2, "y")
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
# MO-BAL-01 (document 22)
# ------------------------------------------------------------------------------------------------
def fig_disque(r, out):
    d = r["equilibrage"]["disque"]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    ax.set_aspect("equal"), ax.axis("off")
    ax.add_patch(Circle((0, 0), 65, fc="#dfe6ec", ec=BLEU, lw=1.5))
    ax.add_patch(Circle((0, 0), 10, fc="white", ec=BLEU, lw=1.2))
    ax.add_patch(Rectangle((-2, 9), 4, 4, fc=BLEU))
    for k in range(d["trous"]):
        a = np.radians(90 - k * d["pas_deg"])
        x, y = d["rayon_mm"] * np.cos(a), d["rayon_mm"] * np.sin(a)
        ax.add_patch(Circle((x, y), 2.6, fc="white", ec="#333", lw=0.8))
        ax.text(1.27 * x, 1.27 * y, f"{k * d['pas_deg']}°", ha="center", va="center", fontsize=7.5)
    ax.plot([0, 0], [12, 72], color=ROUGE, lw=1.2)
    ax.text(3, 70, "Repère 0°", color=ROUGE, fontsize=8)
    ax.add_patch(FancyArrowPatch((-58, -40), (-40, -58), connectionstyle="arc3,rad=0.35", arrowstyle="-|>",
                                 mutation_scale=12, color="#333"))
    ax.text(-74, -64, "Sens de\nrotation", fontsize=7.5)
    ax.annotate("", xy=(d["rayon_mm"] * np.cos(np.radians(-30)), d["rayon_mm"] * np.sin(np.radians(-30))),
                xytext=(0, 0), arrowprops=dict(arrowstyle="<->", color=VERT))
    ax.text(18, -21, f"r = {d['rayon_mm']} mm", color=VERT, fontsize=8)
    ax.text(-6, 2, "Clavette", fontsize=6.5, ha="right")
    ax.set_xlim(-85, 85), ax.set_ylim(-85, 85)
    sauver(fig, out)


def fig_masse(r, out):
    fig, ax = plt.subplots(figsize=(7.6, 2.8))
    ax.set_xlim(0, 100), ax.set_ylim(0, 40), ax.axis("off")
    ax.add_patch(Rectangle((5, 12), 28, 16, fc="#cfd8dc", ec="#333"))
    ax.text(19, 20, "Motoréducteur\nWF20 DR63M4", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((33, 18.5), 30, 3, fc="#90a4ae", ec="#333"))
    ax.text(48, 15, "Arbre de sortie (n / i)", ha="center", fontsize=7.5)
    ax.add_patch(Rectangle((58, 4), 4, 32, fc="#dfe6ec", ec=BLEU, lw=1.2))
    ax.add_patch(Rectangle((61.5, 30), 5, 3, fc="#555"))
    ax.add_patch(Rectangle((66.5, 30.4), 2.2, 2.2, fc="#555"))
    ax.annotate("Vis M4 + rondelles\n+ écrou frein (masse pesée)", xy=(67, 32.5), xytext=(74, 34), fontsize=7.5,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("Disque d'essai\n(demi-clavette)", xy=(60, 10), xytext=(72, 6), fontsize=7.5,
                arrowprops=dict(arrowstyle="->"))
    ax.add_patch(Rectangle((55, 1), 15, 38, fill=False, ec=GRIS, ls="--"))
    ax.text(62.5, 39.5, "Carter transparent", fontsize=7, ha="center", color=GRIS)
    ax.annotate("Capteur S1 (bride côté A)", xy=(30, 26), xytext=(4, 36), fontsize=7.5,
                arrowprops=dict(arrowstyle="->"))
    ax.add_patch(Rectangle((28, 26), 3, 2, fc=ORANGE))
    sauver(fig, out)


def fig_polaire(r, out):
    c = r["equilibrage"]["calc_exemple"]
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    ax.set_aspect("equal")
    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(c["v0"] * np.cos(th), c["v0"] * np.sin(th), color=BLEU, lw=1.4, label="V0")
    cols = (ORANGE, VERT, ROUGE)
    for k, (ang, v) in enumerate(((0, c["v1"]), (120, c["v2"]), (240, c["v3"]))):
        cx, cy = -c["t"] * np.cos(np.radians(90 - ang)), -c["t"] * np.sin(np.radians(90 - ang))
        ax.plot(cx + v * np.cos(th), cy + v * np.sin(th), color=cols[k], lw=1, ls="--", label=f"V{k + 1} ({ang}°)")
        ax.plot(cx, cy, "o", color=cols[k], ms=4)
    a = np.radians(90 - c["phi"])
    ax.annotate("", xy=(c["v0"] * np.cos(a), c["v0"] * np.sin(a)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.4))
    ac = np.radians(90 - c["angle_corr"])
    ax.annotate("", xy=(1.4 * np.cos(ac), 1.4 * np.sin(ac)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=VERT, lw=1.8))
    ax.text(1.5 * np.cos(ac), 1.5 * np.sin(ac), "Correction", color=VERT, fontsize=8)
    ax.axhline(0, color="#999", lw=0.5), ax.axvline(0, color="#999", lw=0.5)
    ax.text(0.05, 3.35, "0°", fontsize=8)
    ax.set_xlim(-3.6, 3.6), ax.set_ylim(-3.6, 3.6)
    ax.legend(fontsize=7, loc="lower right")
    virgule(ax)
    ax.set_xlabel("Amplitude à 1X (mm/s RMS)")
    sauver(fig, out)


def fig_spectre_equilibrage(r, out):
    c = r["equilibrage"]["calc_exemple"]
    f, a, _ = spectre(r, c["v0"], 0.78, 0.05, "sortie", seed=6)
    f2, a2, _ = spectre(r, 0.82, 0.3, 0.05, "sortie", seed=7)
    fig, ax = plt.subplots(figsize=(8.0, 2.5))
    ax.plot(f, a, color=ROUGE, lw=1, label="Avant équilibrage")
    ax.plot(f2, a2, color=VERT, lw=1, label="Après équilibrage")
    ax.set_xlim(0, 50), ax.set_xlabel("Fréquence (Hz)"), ax.set_ylabel("mm/s RMS")
    ax.legend(fontsize=8)
    virgule(ax)
    sauver(fig, out)


def fig_logigramme(r, out):
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.set_xlim(0, 100), ax.set_ylim(0, 100), ax.axis("off")
    etapes = ["Consigner le banc\net vérifier l'absence de tension", "Lancer 0 : mesurer V0",
              "Monter la masse d'essai à 0°,\npuis 120° et 240° : V1, V2, V3", "Calculer T, φ et m_c",
              "Monter m_c à φ + 180°,\nretirer la masse d'essai", "Lancer de contrôle"]
    ys = np.linspace(92, 22, len(etapes))
    for k, (y, e) in enumerate(zip(ys, etapes)):
        boite(ax, 30, y, 36, 9, e, "#e3ecf3")
        if k:
            fleche(ax, 30, ys[k - 1] - 4.5, 30, y + 4.5)
    boite(ax, 30, 6, 36, 8, "Critères du § 8.3 respectés ?", "#fff3e0", ORANGE)
    fleche(ax, 30, ys[-1] - 4.5, 30, 10)
    boite(ax, 78, 6, 30, 8, "Fiche REG-INC-01\net référence à refaire", "#e8f5e9", VERT)
    fleche(ax, 48, 6, 63, 6, "oui", dy=1.5)
    ax.add_patch(FancyArrowPatch((12, 6), (12, ys[1]), connectionstyle="arc3,rad=0", arrowstyle="-|>",
                                 mutation_scale=9, color="#333"))
    ax.plot([12, 12], [6, 6], color="#333")
    ax.text(9, 40, "non : repartir\ndu nouvel état", fontsize=7, rotation=90, va="center")
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
# Manuel du banc (document 23)
# ------------------------------------------------------------------------------------------------
def fig_cablage(r, out):
    fig, ax = plt.subplots(figsize=(8.4, 5.0))
    ax.set_xlim(0, 100), ax.set_ylim(0, 100), ax.axis("off")
    boite(ax, 50, 50, 22, 44, "", "#e3f2fd")
    ax.text(50, 70, "Arduino Mega 2560", ha="center", fontsize=9, fontweight="bold")
    broches = [("20 SDA / 21 SCL", 62), ("50 MISO / 51 MOSI / 52 SCK", 55), ("D10 (CS)", 48), ("D53 (CS)", 41),
               ("A1", 34), ("D7", 29)]
    for txt, y in broches:
        ax.text(50, y, txt, ha="center", fontsize=7)
    mods = [(12, 82, "S1 — MPU6050\n(I2C 0x68)", 62), (12, 55, "S2 — MAX31865\n+ PT100 2 fils", 48),
            (88, 55, "Carte microSD", 41), (12, 25, "S3 — SEN0287\n(pince 5 A)", 34), (88, 25, "Bouton\nd'événement", 29)]
    for x, y, txt, yb in mods:
        boite(ax, x, y, 20, 12, txt, "#fff8e1", ORANGE)
        x1 = x + 10 if x < 50 else x - 10
        x2 = 39 if x < 50 else 61
        ax.plot([x1, x2], [y, yb], color=BLEU if "S1" in txt or "S3" in txt else ROUGE, lw=1.1)
    ax.plot([22, 39], [55, 55], color=ROUGE, lw=1.1)
    ax.plot([78, 61], [55, 55], color=ROUGE, lw=1.1)
    boite(ax, 88, 82, 20, 12, "PC (USB série\n230 400 bauds)", "#eceff1", GRIS)
    ax.plot([78, 61], [82, 70], color=GRIS, lw=1.1)
    ax.text(50, 24, "Alimentation 5 V / GND commune à tous les modules", ha="center", fontsize=7, style="italic")
    ax.text(30, 58, "bus SPI", fontsize=6.5, color=ROUGE)
    sauver(fig, out)


def fig_eclate(r, out):
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    ax.set_xlim(0, 120), ax.set_ylim(0, 40), ax.axis("off")
    pieces = [(4, 14, 8, 12, "#b0bec5"), (14, 15, 4, 10, "#78909c"), (20, 12, 22, 16, "#cfd8dc"),
              (24, 18.5, 30, 3, "#90a4ae"), (44, 15, 4, 10, "#78909c"), (50, 10, 4, 20, "#b0bec5"),
              (56, 13, 18, 14, "#cfd8dc"), (76, 17, 12, 6, "#90a4ae"), (90, 8, 16, 24, "#dfe6ec")]
    for x, y, w, h, c in pieces:
        ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#333", lw=0.8))
    ax.add_patch(Rectangle((27, 28), 8, 5, fc="#eceff1", ec="#333", lw=0.8))
    rep = {6: (8, 26), 5: (8, 14), 4: (16, 25), 1: (31, 12), 7: (31, 33), 2: (40, 21), 3: (46, 25), 8: (52, 30),
           9: (65, 27), 10: (82, 23), 11: (98, 32)}
    for k, (x, y) in rep.items():
        ax.add_patch(Circle((x, y + 3.5), 2.0, fc="white", ec=BLEU))
        ax.text(x, y + 3.5, str(k), ha="center", va="center", fontsize=7.5, color=BLEU, fontweight="bold")
        ax.plot([x, x], [y + 1.5, y], color=BLEU, lw=0.6)
    sauver(fig, out)


def fig_synoptique(r, out):
    fig, ax = plt.subplots(figsize=(8.4, 2.4))
    ax.set_xlim(0, 100), ax.set_ylim(0, 30), ax.axis("off")
    etapes = [("Capteurs\nS1 S2 S3", "#fff8e1"), ("Arduino Mega\nfenêtres de 10 s", "#e3f2fd"),
              ("Carte microSD\nCSV horodaté", "#e3f2fd"), ("PC : acquisition\nJSON → API", "#eceff1"),
              ("Modèle de\nsurveillance", "#e8f5e9"), ("Règles R-01\nà R-12", "#e8f5e9")]
    xs = np.linspace(8, 92, len(etapes))
    for k, (x, (t, c)) in enumerate(zip(xs, etapes)):
        boite(ax, x, 15, 14, 12, t, c, fs=7.2)
        if k:
            fleche(ax, xs[k - 1] + 7, 15, x - 7, 15)
    sauver(fig, out)


def fig_implantation(r, out):
    fig, ax = plt.subplots(figsize=(8.0, 3.0))
    ax.set_xlim(0, 100), ax.set_ylim(0, 40), ax.axis("off")
    ax.add_patch(Rectangle((10, 10), 34, 18, fc="#cfd8dc", ec="#333"))
    ax.add_patch(Rectangle((44, 12), 18, 14, fc="#b0bec5", ec="#333"))
    ax.add_patch(Rectangle((62, 17.5), 14, 3, fc="#90a4ae", ec="#333"))
    ax.add_patch(Rectangle((76, 6), 4, 26, fc="#dfe6ec", ec=BLEU))
    ax.add_patch(Rectangle((40, 26), 3, 2.5, fc=ORANGE, ec="#333"))
    ax.add_patch(Rectangle((32, 28), 6, 2, fc=ROUGE, ec="#333"))
    ax.text(27, 19, "Moteur DR63M4", ha="center", fontsize=8), ax.text(53, 19, "Réducteur\nWF20", ha="center", fontsize=7.5)
    ax.annotate("S1 MPU6050 : X radial horizontal,\nY radial vertical, Z axial", xy=(41.5, 28.5), xytext=(46, 35), fontsize=7.5,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("S2 PT100 sous collier", xy=(35, 30), xytext=(4, 35), fontsize=7.5, arrowprops=dict(arrowstyle="->"))
    ax.annotate("S3 pince sur L1\n(armoire)", xy=(12, 12), xytext=(0, 1), fontsize=7.5, arrowprops=dict(arrowstyle="->"))
    ax.text(78, 3, "Disque d'essai", ha="center", fontsize=7.5)
    ax.annotate("", xy=(44, 4), xytext=(44, 8), arrowprops=dict(arrowstyle="-", color="#333"))
    ax.text(44, 1, "Côté A (bride)", fontsize=7, ha="center")
    sauver(fig, out)


def fig_acquisition(r, out):
    d = simuler(r, "normal", seed=3)
    ref = r["reference_exploitation"]
    t = d.time_s / 60
    i = recaler(d.current_a, 0, 0, d.current_a[d.state if False else d.current_a > 0.05].median(), ref["en_charge"]["courant"])
    v = recaler(d.vibration_mm_s, 0, 0, d.vibration_mm_s[d.current_a > 0.05].median(), ref["en_charge"]["vib"])
    fig, axs = plt.subplots(3, 1, figsize=(8.2, 4.4), sharex=True)
    axs[0].plot(t, v, color=BLEU, lw=0.8), axs[0].set_ylabel("Vibration\n(mm/s RMS)")
    axs[1].plot(t, np.clip(i, 0, 4.5), color=ORANGE, lw=0.8), axs[1].set_ylabel("Courant (A)")
    axs[2].plot(t, d.temperature_c, color=ROUGE, lw=0.9), axs[2].set_ylabel("Température\n(°C)")
    axs[2].set_xlabel("Temps depuis le début de la session (min)")
    for ax in axs:
        virgule(ax)
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
# Gamme de contrôle qualité (document 24)
# ------------------------------------------------------------------------------------------------
def fig_xbar_r(r, out):
    s = r["spc"]
    x = np.arange(len(s["lots"]))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.4, 4.6), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    a1.plot(x, s["xbar"], "o-", color=BLEU, ms=4, lw=1)
    for k, c, ls in (("lcs", ROUGE, "--"), ("lc", VERT, "-"), ("lci", ROUGE, "--")):
        a1.axhline(s["lim"][k], color=c, ls=ls, lw=1)
        a1.text(len(x) - 0.4, s["lim"][k], {"lcs": "LCS", "lc": "LC", "lci": "LCI"}[k], fontsize=7.5, color=c,
                va="center")
    hors = [k for k, v in enumerate(s["xbar"]) if not s["lim"]["lci"] <= v <= s["lim"]["lcs"]]
    a1.plot(hors, [s["xbar"][k] for k in hors], "o", color=ROUGE, ms=7, mfc="none", mew=1.5)
    a1.set_ylabel("Moyenne X̄ (N)")
    a1.axvspan(-0.5, s["nb_base"] - 0.5, color="#eceff1", alpha=0.6, zorder=0)
    a1.text(0, a1.get_ylim()[1] - 0.3, "Période de calcul des limites", fontsize=7, va="top")
    a2.plot(x, s["r"], "o-", color=BLEU, ms=3.5, lw=1)
    a2.axhline(s["lim"]["r_lcs"], color=ROUGE, ls="--", lw=1), a2.axhline(s["lim"]["r_lc"], color=VERT, lw=1)
    a2.set_ylabel("Étendue R (N)")
    a2.set_xticks(x, s["lots"], rotation=60, fontsize=7)
    a2.set_xlabel("Lot")
    virgule(a1, "y"), virgule(a2, "y")
    sauver(fig, out)


def fig_capabilite(r, out):
    s = r["spc"]
    vals = np.concatenate(s["mesures"][: s["nb_base"]])
    fig, ax = plt.subplots(figsize=(7.4, 2.8))
    ax.hist(vals, bins=12, color="#90caf9", ec=BLEU)
    ax.axvline(s["lsi"], color=ROUGE, lw=1.6)
    ax.text(s["lsi"] + 0.1, ax.get_ylim()[1] * 0.9, "Limite inférieure\n18 N", color=ROUGE, fontsize=7.5)
    xs = np.linspace(17, 30, 200)
    mu, sg = vals.mean(), s["sigma_est"]
    ax.plot(xs, len(vals) * (vals.max() - vals.min()) / 12 * np.exp(-0.5 * ((xs - mu) / sg) ** 2) / (sg * np.sqrt(2 * np.pi)),
            color=BLEU, lw=1.2)
    ax.set_xlabel("Effort d'arrachement du rabat (N)"), ax.set_ylabel("Nombre de cartons")
    virgule(ax, "x")
    sauver(fig, out)


def fig_temperature_colle(r, out):
    p = r["qualite"]["temperature_colle"]
    s = r["spc"]
    rng = np.random.default_rng(p["seed"])
    v = rng.normal(p["moyenne"], p["sigma"], len(s["lots"]))
    fig, ax = plt.subplots(figsize=(8.2, 2.4))
    ax.plot(range(len(v)), v, "o-", color=BLEU, ms=3.5, lw=1)
    for y, c in ((155, ROUGE), (175, ROUGE), (165, VERT)):
        ax.axhline(y, color=c, ls="--" if c == ROUGE else "-", lw=1)
    ax.set_ylim(150, 180), ax.set_ylabel("Température (°C)")
    ax.set_xticks(range(len(v)), s["lots"], rotation=60, fontsize=7)
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
# Rapport de fiabilité (document 25)
# ------------------------------------------------------------------------------------------------
def fig_semaines(r, out):
    s = r["fia"]["semaines"]
    k = sorted(s)
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.bar([f"S{w}" for w in k], [s[w] for w in k], color=BLEU, width=0.6)
    ax.set_ylabel("Nombre d'arrêts"), ax.set_xlabel("Semaine (novembre 2026)")
    ax.grid(axis="x")
    sauver(fig, out)


def fig_pareto(r, out):
    a = r["fia"]["arrets"]
    n = np.array([x["nombre"] for x in a])
    fig, ax = plt.subplots(figsize=(8.2, 3.2))
    import textwrap
    noms = [textwrap.fill(x["cause"].replace(" (REG-INC-01)", ""), 13, break_long_words=False) for x in a]
    ax.bar(range(len(n)), n, color=BLEU, width=0.65)
    ax.set_xticks(range(len(n)), noms, fontsize=7, rotation=0)
    ax.set_ylabel("Nombre d'arrêts")
    ax2 = ax.twinx()
    ax2.plot(range(len(n)), 100 * np.cumsum(n) / n.sum(), "o-", color=ORANGE, ms=4)
    ax2.axhline(80, color=GRIS, ls=":", lw=1)
    ax2.set_ylim(0, 105), ax2.set_ylabel("Cumul (%)"), ax2.grid(False)
    sauver(fig, out)


def fig_mtbf(r, out):
    m = r["fia"]["mensuel"]
    fig, ax = plt.subplots(figsize=(7.4, 2.6))
    ax.plot([x["mois"] for x in m], [x["mtbf_h"] for x in m], "o-", color=BLEU, lw=1.4)
    ax.set_ylabel("MTBF (h)")
    ax.axvline(2.5, color=GRIS, ls="--", lw=1)
    ax.text(2.55, ax.get_ylim()[0] + 10, "Mise en service\nde la surveillance", fontsize=7, color=GRIS)
    sauver(fig, out)


def fig_camembert(r, out):
    a = sorted(r["fia"]["arrets"], key=lambda x: -x["duree_min"])
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    cols = ["#0b3a5b", "#1f6f9f", "#4f9fcf", "#8fc3e3", "#e07b00", "#f2b366", "#bbbbbb"]
    w, _, _ = ax.pie([x["duree_min"] for x in a], colors=cols[: len(a)], startangle=90, counterclock=False,
                     autopct=lambda p: fr(round(p)) + " %" if p > 4 else "", pctdistance=0.75,
                     textprops={"fontsize": 7.5, "color": "white"}, wedgeprops={"ec": "white"})
    ax.legend(w, [x["cause"].replace(" (REG-INC-01)", "") for x in a], fontsize=7.5, loc="center left",
              bbox_to_anchor=(1.0, 0.5), frameon=False)
    ax.axis("equal")
    sauver(fig, out)


def fig_dispo(r, out):
    m = r["fia"]["mensuel"]
    fig, ax = plt.subplots(figsize=(7.4, 2.6))
    ax.bar([x["mois"] for x in m], [100 * x["dispo_ligne"] for x in m], color=BLEU, width=0.6)
    ax.axhline(96.5, color=ORANGE, ls="--", lw=1)
    ax.text(-0.3, 96.53, "Objectif", fontsize=7, color=ORANGE)
    ax.set_ylim(95.5, 97.5), ax.set_ylabel("Disponibilité ligne L1 (%)")
    virgule(ax, "y")
    ax.grid(axis="x")
    sauver(fig, out)


def fig_vib_banc(r, out):
    rng = np.random.default_rng(21)
    jours = jours = [date(2026, 9, 1) + timedelta(days=k) for k in range(91)]
    v = r["reference_exploitation"]["en_charge"]["vib"] + rng.normal(0, 0.02, len(jours))
    for inc in r["incidents"]:
        if inc["equipement"] == "BANC-ICAM-01" and inc["date"] <= "2026-11-30":
            k = (date.fromisoformat(inc["date"]) - jours[0]).days
            v[k] = inc["vib_rad"]
    fig, ax = plt.subplots(figsize=(8.2, 2.5))
    ax.plot(jours, v, color=BLEU, lw=1)
    ax.set_ylabel("vib_rad max du jour\n(mm/s RMS)")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    virgule(ax, "y")
    sauver(fig, out)


# ------------------------------------------------------------------------------------------------
def toutes(r=None) -> list[str]:
    r = r or charger()
    import matplotlib.dates  # noqa: F401
    fonctions = {
        "diag_arbre": fig_arbre_decision, "diag_zones": fig_zones_iso, "diag_spectres": fig_spectres_types,
        "diag_surcharge": fig_surcharge_type,
        "bal_disque": fig_disque, "bal_masse": fig_masse, "bal_polaire": fig_polaire,
        "bal_spectre": fig_spectre_equilibrage, "bal_logigramme": fig_logigramme,
        "banc_cablage": fig_cablage, "banc_eclate": fig_eclate, "banc_synoptique": fig_synoptique,
        "banc_implantation": fig_implantation, "banc_acquisition": fig_acquisition,
        "cq_xbar_r": fig_xbar_r, "cq_capabilite": fig_capabilite, "cq_temperature": fig_temperature_colle,
        "fia_semaines": fig_semaines, "fia_pareto": fig_pareto, "fia_mtbf": fig_mtbf,
        "fia_camembert": fig_camembert, "fia_dispo": fig_dispo, "fia_vib_banc": fig_vib_banc,
    }
    for nom, f in fonctions.items():
        f(r, nom)
    faites = list(fonctions)
    for inc in r["incidents"]:
        fig = inc.get("figure")
        if not fig:
            continue
        nom = "inc_" + inc["id"][-3:]
        {"spectre": fig_spectre_inc, "courbe": fig_courbe_inc, "saut": fig_saut_inc,
         "tendance": fig_tendance_inc}[fig["type"]](r, inc, nom)
        faites.append(nom)
    return faites


if __name__ == "__main__":
    noms = toutes()
    print(f"{len(noms)} figures dans {OUT}")
