"""Moteur de règles minimal : applique regles_diagnostic.yaml à une fenêtre de mesures.

Le moteur décide quelles règles R-xx sont déclenchées ; le LLM ne fait que les expliquer en les citant.
Les conditions du YAML sont de courtes expressions Python évaluées dans un bac à sable
(noms, nombres, comparaisons, and/or/not, min/max/abs, None ; rien d'autre n'est autorisé).

Le YAML est la version machine de la note NT-DIAG-01 (docs/internes/20_REGLES_diagnostic_banc.md).

Usage (depuis apps/knowledge/rules) :
    python regles.py
        -> vérifie que chaque incident du registre (../incidents/registre_incidents.csv)
           déclenche bien les règles qu'il annonce.
"""
import argparse
import ast
import csv
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

ALLOWED = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.BinOp,
           ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt,
           ast.GtE, ast.Is, ast.IsNot, ast.Name, ast.Load, ast.Constant, ast.Call)
FUNCS = {"min": min, "max": max, "abs": abs}


def safe_eval(expr: str, env: dict):
    tree = ast.parse(expr.replace("R-0", "R_0").replace("R-1", "R_1"), mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            raise ValueError(f"élément interdit dans une condition : {type(node).__name__}")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in FUNCS):
            raise ValueError("seuls min, max et abs sont autorisés")
    return eval(compile(tree, "<regle>", "eval"), {"__builtins__": {}}, {**FUNCS, **env})


def to_value(v: str):
    v = (v or "").strip()
    if v == "":
        return None
    if v.lower() in ("true", "vrai", "oui"):
        return True
    if v.lower() in ("false", "faux", "non"):
        return False
    try:
        return float(v.replace(",", "."))
    except ValueError:
        return v


class Moteur:
    def __init__(self, path: Path):
        self.cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.regles = {r["id"]: r for r in self.cfg["regles"]}

    def zone(self, vib: float) -> str:
        for z in self.cfg["zones_iso_classe_I"]:
            if z["max"] is None or vib < z["max"]:
                return z["zone"]

    def evaluer(self, mesures: dict) -> dict:
        env = dict(self.cfg["constantes"])
        env.update(mesures)
        for name, expr in self.cfg["derivees"].items():
            try:
                env[name] = safe_eval(expr, env)
            except (TypeError, ZeroDivisionError):
                env[name] = None

        actives = []
        # Gardes d'abord : des données invalides interdisent tout diagnostic.
        if safe_eval(self.regles["R-10"]["condition"].replace("\n", " "), env):
            return {"zone": None, "regles": ["R-10"]}
        transitoire = safe_eval(self.regles["R-11"]["condition"], env)
        if transitoire:
            actives.append("R-11")

        zone = self.zone(env["vib_max"])
        actives.append("R-01")
        env["R_02"] = bool(safe_eval(self.regles["R-02"]["condition"], env))
        if env["R_02"]:
            actives.append("R-02")
        for rid in ("R-03", "R-04", "R-05", "R-06", "R-07", "R-08", "R-09"):
            if safe_eval(self.regles[rid]["condition"].replace("\n", " "), env):
                actives.append(rid)
        causes = [r for r in actives if r in ("R-03", "R-04", "R-05", "R-06", "R-07", "R-08", "R-09")]
        score = env.get("score_anomalie")
        if not causes and not transitoire and score is not None and score >= env["seuil_anomalie"]:
            actives.append("R-12")
        return {"zone": zone, "regles": actives}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--regles", type=Path, default=HERE / "regles_diagnostic.yaml")
    ap.add_argument("--incidents", type=Path, default=HERE.parent / "incidents" / "registre_incidents.csv")
    args = ap.parse_args()

    moteur = Moteur(args.regles)
    with args.incidents.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    champs = list(moteur.cfg["features"])
    ok = 0
    for row in rows:
        mesures = {k: to_value(row.get(k, "")) for k in champs}
        res = moteur.evaluer(mesures)
        attendues = set(filter(None, row["regles_declenchees"].replace(" ", "").split("+")))
        obtenues = set(res["regles"]) - {"R-01"}
        zone_ok = (row["zone_iso"] or None) == res["zone"]
        bon = attendues == obtenues and zone_ok
        ok += bon
        print(f"{row['id']:9} {'OK ' if bon else 'ÉCART'} attendu={'+'.join(sorted(attendues)):18} "
              f"obtenu={'+'.join(sorted(obtenues)):18} zone={res['zone']} (CSV {row['zone_iso'] or '-'})")
    print(f"\n{ok}/{len(rows)} incidents cohérents avec les règles")


if __name__ == "__main__":
    main()
