"""Génère les PDF des documents internes (n° 20 et suivants) depuis leurs gabarits et le référentiel.

Chaîne :
  1. referentiel.py charge donnees/referentiel.yaml et calcule les valeurs dérivées ; il vérifie que
     chaque incident du registre déclenche bien les règles annoncées, et exporte le registre en CSV
     (../../incidents/registre_incidents.csv, lu par rules/regles.py).
  2. figures.py génère les figures PNG dans ../private/_figures/.
  3. Chaque gabarit NN_*.md est rendu avec Jinja2 (valeurs, tableaux, figures numérotées), puis
     converti par pandoc (Markdown -> HTML) et Chromium via Playwright (HTML -> PDF) : page de garde
     (cartouche, historique des révisions, sommaire), en-tête, pied de page, pagination.
  4. Un gabarit dont l'en-tête porte « scan: true » est ensuite imprimé en images, dégradé comme une
     numérisation (rotation, bruit, niveaux de gris, JPEG) et réassemblé en PDF sans couche texte.

Un fichier dont l'en-tête porte « gabarit: <autre fichier> » réutilise ce gabarit avec d'autres
paramètres (exemple : 26 = NT-DIAG-01 Rév. A, 27 = NT-DIAG-02 des convoyeurs).

Usage :
    python build_pdf.py                 # tous les documents
    python build_pdf.py 22_ 28_         # seulement ceux dont le nom commence ainsi
Prérequis : pandoc, pdftoppm (poppler), Node.js avec playwright et Chromium,
Python avec les paquets de requirements.txt.
"""
import html
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import jinja2
import numpy as np
import yaml
from PIL import Image, ImageFilter

import figures
import referentiel
from referentiel import charger, date_fr, fr, pct

SOURCES = Path(__file__).resolve().parent             # apps/knowledge/docs/internes
KNOWLEDGE = SOURCES.parent.parent                     # apps/knowledge
OUT = KNOWLEDGE / "docs" / "private"

CSS = """
@page { size: A4; margin: 22mm 16mm 20mm 16mm; }
body { font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif; font-size: 9.6pt; line-height: 1.38; color: #111; }
h1 { font-size: 17pt; margin: 0 0 4mm 0; color: #0b3a5b; border-bottom: 2pt solid #0b3a5b; padding-bottom: 2mm; }
h2 { font-size: 12.5pt; color: #0b3a5b; border-bottom: 1.2pt solid #0b3a5b; padding-bottom: 1mm; margin: 6mm 0 2.5mm 0; break-after: avoid; }
h3 { font-size: 10.5pt; color: #0b3a5b; margin: 4mm 0 1.5mm 0; break-after: avoid; }
table { border-collapse: collapse; width: 100%; table-layout: auto; margin: 1mm 0 3mm 0; font-size: 8.6pt; break-inside: auto; }
th, td { border: 0.6pt solid #888; padding: 1.2mm 1.8mm; vertical-align: top; text-align: left; }
th, td.th { background: #e3ecf3; font-weight: bold; }
tr { break-inside: avoid; }
blockquote { margin: 3mm 0; padding: 2mm 3mm; border-left: 3pt solid #0b3a5b; background: #f4f6f8; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; }
ul, ol { margin: 1mm 0 2mm 0; padding-left: 6mm; }
li { margin: 0.6mm 0; }
figure { margin: 3mm 0 4mm 0; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption, p.legende { font-size: 8.6pt; font-style: italic; color: #333; margin-top: 1mm; }
p.legende { margin: 3mm 0 0.5mm 0; text-align: left; break-after: avoid; }
.cartouche { margin-top: 2mm; } .cartouche td { font-size: 8.6pt; }
.cartouche td.lbl { width: 17%; background: #eef2f6; font-weight: bold; }
.revs th, .revs td { font-size: 8.4pt; }
p.bloc { font-weight: bold; color: #0b3a5b; margin: 4mm 0 1mm 0; font-size: 10pt; }
ul.toc { list-style: none; padding-left: 0; columns: 2; font-size: 9pt; margin-bottom: 4mm; }
ul.toc li { margin: 0.4mm 0; }
.saut { break-before: page; }
.fiche { break-before: page; }
td.c { text-align: center; }
table.recap td { font-size: 7.8pt; padding: 0.8mm 1.2mm; }
"""

CSS_SCAN = """
body { font-family: 'Liberation Serif', 'DejaVu Serif', serif; font-size: 10.5pt; }
h1 { font-family: 'Liberation Sans', sans-serif; color: #000; border-bottom: 1.5pt solid #000; font-size: 15pt; }
h2 { font-family: 'Liberation Sans', sans-serif; color: #000; border-bottom: 0.8pt solid #000; font-size: 11pt; }
th, td.th { background: #eee; }
.manuscrit { font-family: 'DejaVu Sans Mono', monospace; color: #1a237e; font-size: 10.5pt; }
.tampon { border: 2pt solid #8b0000; color: #8b0000; display: inline-block; padding: 2mm 4mm; transform: rotate(-6deg);
          font-family: 'Liberation Sans', sans-serif; font-weight: bold; margin: 4mm 0 0 10mm; }
"""

NODE = r"""
const { chromium } = require('playwright');
const [,, input, output, header, footer] = process.argv;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + input, { waitUntil: 'load' });
  await page.pdf({ path: output, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: header, footerTemplate: footer,
    margin: { top: '20mm', bottom: '18mm', left: '16mm', right: '16mm' } });
  await browser.close();
})();
"""


# ------------------------------------------------------------------------------------------------
# Numérotation des figures et tableaux d'un document
# ------------------------------------------------------------------------------------------------
class Numeros:
    def __init__(self):
        self.f = 0
        self.t = 0

    def fig(self, nom: str, legende: str, largeur: int = 100) -> str:
        self.f += 1
        chemin = figures.OUT / f"{nom}.png"
        if not chemin.exists():
            raise FileNotFoundError(chemin)
        return f"\n\n![Figure {self.f} — {legende}]({chemin}){{width={largeur}%}}\n\n"

    def tab(self, legende: str) -> str:
        self.t += 1
        return f'\n\n<p class="legende">Tableau {self.t} — {legende}</p>\n\n'


def split_front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        _, front, body = text.split("---", 2)
        return yaml.safe_load(front) or {}, body
    return {}, text


def rendre(src: Path, r: dict) -> tuple[dict, str]:
    """Rend le gabarit Jinja d'un document (ou celui qu'il désigne) et renvoie (méta, Markdown)."""
    meta0, corps = split_front_matter(src.read_text(encoding="utf-8"))
    params = dict(meta0)
    if "gabarit" in meta0:
        texte = (SOURCES / meta0["gabarit"]).read_text(encoding="utf-8")
    else:
        texte = src.read_text(encoding="utf-8")
    env = jinja2.Environment(undefined=jinja2.StrictUndefined, trim_blocks=True, lstrip_blocks=True,
                             keep_trailing_newline=True)
    env.filters.update(fr=fr, pct=pct, date_fr=date_fr)
    num = Numeros()
    rendu = env.from_string(texte).render(r=r, p=params, fig=num.fig, tab=num.tab, fr=fr, pct=pct)
    meta, body = split_front_matter(rendu.lstrip())
    for k, v in meta0.items():
        if k != "gabarit":
            meta.setdefault(k, v)
    return meta, body


def cartouche(meta: dict) -> str:
    e = lambda k: html.escape(str(meta.get(k, "—")))
    return f"""
<table class="cartouche">
<tr><td class="lbl">Type</td><td>{e('type')}</td><td class="lbl">N° de document</td><td><b>{e('numero')}</b></td></tr>
<tr><td class="lbl">Équipement</td><td colspan="3">{e('equipement')}</td></tr>
<tr><td class="lbl">Révision</td><td>{e('revision')}</td><td class="lbl">Date</td><td>{e('date')}</td></tr>
<tr><td class="lbl">Rédigé par</td><td>{e('redige')}</td><td class="lbl">Diffusion</td><td>{e('diffusion')}</td></tr>
<tr><td class="lbl">Vérifié par</td><td>{e('verifie')}</td><td class="lbl">Approuvé par</td><td>{e('approuve')}</td></tr>
</table>"""


def revisions(meta: dict) -> str:
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in rev) + "</tr>"
                   for rev in meta.get("revisions", []))
    return ('<p class="bloc">Historique des révisions</p><table class="revs"><tr><th>Rév.</th><th>Date</th>'
            f'<th>Nature de la modification</th><th>Auteur</th></tr>{rows}</table>')


def sommaire(body_html: str) -> str:
    titres = re.findall(r"<h2[^>]*>(.*?)</h2>", body_html, flags=re.S)
    return '<p class="bloc">Sommaire</p><ul class="toc">' + "".join(f"<li>{t}</li>" for t in titres) + "</ul>"


def vers_html(meta: dict, body: str, scan: bool) -> str:
    body_html = subprocess.run(["pandoc", "-f", "markdown-yaml_metadata_block", "-t", "html5"],
                               input=body, capture_output=True, text=True, check=True).stdout
    body_html = re.sub(r"<colgroup>.*?</colgroup>", "", body_html, flags=re.S)
    garde = cartouche(meta) + revisions(meta) + ("" if scan else sommaire(body_html))
    body_html = body_html.replace("</h1>", "</h1>" + garde, 1)
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>{html.escape(meta.get('titre', ''))}</title><style>{CSS}{CSS_SCAN if scan else ''}</style></head>
<body>{body_html}</body></html>"""


def imprimer(meta: dict, page: str, out: Path, node: Path, tmp: Path) -> None:
    html_path = tmp / (out.stem + ".html")
    html_path.write_text(page, encoding="utf-8")
    small = "font-family: Liberation Sans, Arial; font-size: 7.5pt; color: #333; width: 100%; padding: 0 16mm;"
    ident = f"{html.escape(meta.get('numero', ''))} — Rév. {html.escape(str(meta.get('revision', '')))}"
    header = (f'<div style="{small} display:flex; justify-content:space-between; border-bottom:0.5pt solid #999; '
              f'margin:0 16mm; padding:0 0 1mm 0;"><span>{html.escape(meta.get("titre", ""))}</span>'
              f'<span><b>{ident}</b></span></div>')
    footer = (f'<div style="{small} display:flex; justify-content:space-between;">'
              f'<span>{html.escape(meta.get("type", ""))}</span><span>{ident}</span>'
              f'<span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
    subprocess.run(["node", str(node), str(html_path), str(out), header, footer], check=True)


def numeriser(pdf: Path, tmp: Path, seed: int = 3) -> None:
    """Transforme un PDF en « scan » : images 150 dpi, légère rotation, bruit, niveaux de gris, JPEG."""
    rng = np.random.default_rng(seed)
    base = tmp / "scan"
    subprocess.run(["pdftoppm", "-r", "150", "-gray", "-png", str(pdf), str(base)], check=True)
    pages = []
    for k, png in enumerate(sorted(tmp.glob("scan*.png"))):
        im = Image.open(png).convert("L")
        im = im.rotate(float(rng.uniform(-1.2, 1.2)), resample=Image.BICUBIC, expand=False, fillcolor=255)
        a = np.asarray(im, dtype=np.float32)
        a = a * 0.93 + 10 + rng.normal(0, 7, a.shape)                    # papier grisé + bruit
        a[:, :12] *= 0.6                                                   # ombre de bord de vitre
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=55)
        pages.append(Image.open(io.BytesIO(buf.getvalue())))
    pages[0].save(pdf, "PDF", resolution=150, save_all=True, append_images=pages[1:])


def main() -> None:
    prefixes = sys.argv[1:]
    r = charger()
    ecarts = referentiel.verifier(r) + referentiel.verifier_yaml_regles(r)
    if ecarts:
        sys.exit("Registre incohérent avec les règles :\n" + "\n".join(ecarts))
    referentiel.exporter_csv(r)
    figures.toutes(r)
    docs = sorted(p for p in SOURCES.glob("*.md") if re.match(r"\d\d_", p.name)
                  and (not prefixes or p.name.startswith(tuple(prefixes))))
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        node = tmp / "render.js"
        node.write_text(NODE, encoding="utf-8")
        for src in docs:
            meta, body = rendre(src, r)
            scan = bool(meta.get("scan"))
            out = OUT / f"{src.stem}.pdf"
            imprimer(meta, vers_html(meta, body, scan), out, node, tmp)
            if scan:
                numeriser(out, tmp)
            print("PDF :", out.relative_to(KNOWLEDGE))


if __name__ == "__main__":
    main()
