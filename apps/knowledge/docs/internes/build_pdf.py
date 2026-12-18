"""Génère les PDF des documents internes (20, 21, 22...) à partir de leurs sources Markdown.

Sources : docs/internes/NN_*.md, avec un bloc d'en-tête YAML (numero, type, titre, revision, date,
equipement, redige, verifie, approuve, diffusion, revisions). Tout .md de ce dossier dont le nom
commence par deux chiffres est un document ; README.md et MAINTENANCE.md sont ignorés.
Le registre 21 est d'abord régénéré depuis incidents/registre_incidents.csv (gen_incidents_md.py).
Sortie  : docs/private/NN_*.pdf, à côté des documents publics : ingest.py les indexe ensemble.

Chaîne : pandoc (Markdown -> HTML) puis Chromium via Playwright (HTML -> PDF) : page de garde
(cartouche, historique des révisions, sommaire), en-tête, pied de page et pagination « Page X / Y ».
Voir MAINTENANCE.md.

Usage :
    python build_pdf.py                 # tous les documents
    python build_pdf.py 22_PROCEDURE    # seulement ceux dont le nom commence ainsi
Prérequis : pandoc, Node.js avec le paquet playwright et Chromium, Python avec pyyaml.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

import gen_incidents_md

SOURCES = Path(__file__).resolve().parent             # apps/knowledge/docs/internes
KNOWLEDGE = SOURCES.parent.parent                     # apps/knowledge
OUT = KNOWLEDGE / "docs" / "private"
REGISTRE_CSV = KNOWLEDGE / "incidents" / "registre_incidents.csv"
REGISTRE_MD = SOURCES / "21_REGISTRE_incidents_DR63.md"

CSS = """
@page { size: A4; margin: 22mm 16mm 20mm 16mm; }
body { font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif; font-size: 9.6pt; line-height: 1.38; color: #111; }
h1 { font-size: 17pt; margin: 0 0 4mm 0; color: #0b3a5b; }
h2 { font-size: 12.5pt; color: #0b3a5b; border-bottom: 1.2pt solid #0b3a5b; padding-bottom: 1mm; margin: 6mm 0 2.5mm 0; break-after: avoid; }
h3 { font-size: 10.5pt; color: #0b3a5b; margin: 4mm 0 1.5mm 0; break-after: avoid; }
table { border-collapse: collapse; width: 100%; table-layout: auto; margin: 2mm 0 3mm 0; font-size: 8.6pt; break-inside: auto; }
th, td { border: 0.6pt solid #888; padding: 1.2mm 1.8mm; vertical-align: top; text-align: left; }
th { background: #e3ecf3; }
tr { break-inside: avoid; }
h3 + table { break-inside: avoid; }
blockquote { margin: 3mm 0; padding: 2mm 3mm; border-left: 3pt solid #0b3a5b; background: #f4f6f8; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; }
ul, ol { margin: 1mm 0 2mm 0; padding-left: 6mm; }
li { margin: 0.6mm 0; }
.cartouche { margin-top: 2mm; } .cartouche td { font-size: 8.6pt; }
.cartouche td.lbl { width: 17%; background: #eef2f6; font-weight: bold; }
.revs th, .revs td { font-size: 8.4pt; }
p.bloc { font-weight: bold; color: #0b3a5b; margin: 4mm 0 1mm 0; font-size: 10pt; }
ul.toc { list-style: none; padding-left: 0; columns: 2; font-size: 9pt; margin-bottom: 4mm; }
ul.toc li { margin: 0.4mm 0; }
h1 { border-bottom: 2pt solid #0b3a5b; padding-bottom: 2mm; }
p strong:first-child { color: inherit; }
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


def split_front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        _, front, body = text.split("---", 2)
        return yaml.safe_load(front), body
    return {}, text


def cartouche(meta: dict) -> str:
    """Cartouche d'en-tête : identification, révision, circuit de validation."""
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
    rows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in rev) + "</tr>"
        for rev in meta.get("revisions", [])
    )
    return ('<p class="bloc">Historique des révisions</p><table class="revs"><tr><th>Rév.</th><th>Date</th>'
            f'<th>Nature de la modification</th><th>Auteur</th></tr>{rows}</table>')


def sommaire(body_html: str) -> str:
    titres = re.findall(r"<h2[^>]*>(.*?)</h2>", body_html, flags=re.S)
    items = "".join(f"<li>{t}</li>" for t in titres)
    return f'<p class="bloc">Sommaire</p><ul class="toc">{items}</ul>'


def build(src: Path, node_script: Path, tmp: Path) -> Path:
    name = src.stem
    meta, body = split_front_matter(src.read_text(encoding="utf-8"))
    body_html = subprocess.run(
        ["pandoc", "-f", "markdown-yaml_metadata_block", "-t", "html5"],
        input=body, capture_output=True, text=True, check=True,
    ).stdout
    # Largeurs de colonnes : laisser le navigateur les adapter au contenu.
    body_html = re.sub(r"<colgroup>.*?</colgroup>", "", body_html, flags=re.S)
    # Page de garde : titre, cartouche, historique des révisions, sommaire.
    garde = cartouche(meta) + revisions(meta) + sommaire(body_html)
    body_html = body_html.replace("</h1>", "</h1>" + garde, 1)
    page = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>{html.escape(meta.get('titre', name))}</title><style>{CSS}</style></head>
<body>{body_html}</body></html>"""
    html_path = tmp / f"{name}.html"
    html_path.write_text(page, encoding="utf-8")

    small = "font-family: Liberation Sans, Arial; font-size: 7.5pt; color: #333; width: 100%; padding: 0 16mm;"
    ident = f"{html.escape(meta.get('numero', ''))} — Rév. {html.escape(str(meta.get('revision', '')))}"
    header = (f'<div style="{small} display:flex; justify-content:space-between; border-bottom:0.5pt solid #999; '
              f'margin:0 16mm; padding:0 0 1mm 0;"><span>{html.escape(meta.get("titre", ""))}</span>'
              f'<span><b>{ident}</b></span></div>')
    footer = (f'<div style="{small} display:flex; justify-content:space-between;">'
              f'<span>{html.escape(meta.get("type", ""))}</span><span>{ident}</span>'
              f'<span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
    out = OUT / f"{name}.pdf"
    subprocess.run(["node", str(node_script), str(html_path), str(out), header, footer], check=True)
    return out


def main() -> None:
    prefixes = sys.argv[1:]
    gen_incidents_md.main(str(REGISTRE_CSV), str(REGISTRE_MD))
    docs = sorted(p for p in SOURCES.glob("*.md") if re.match(r"\d\d_", p.name)
                  and (not prefixes or p.name.startswith(tuple(prefixes))))
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        node_script = tmp / "render.js"
        node_script.write_text(NODE, encoding="utf-8")
        for src in docs:
            print("PDF :", build(src, node_script, tmp).relative_to(KNOWLEDGE))


if __name__ == "__main__":
    main()
