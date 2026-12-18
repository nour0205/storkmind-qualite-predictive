"""Ingestion du corpus RAG.

Convertit les documents du corpus avec Docling, les découpe en passages
(500 mots au plus par défaut, sans jamais couper entre deux pages pour garder
une citation exacte) et les stocke dans une base SQLite avec un index FTS5.

Documents lus : .pdf et .txt du dossier du corpus, et .md dont le nom commence par
deux chiffres (fiches rédigées en Markdown). Un .md est découpé par section « ## » :
une section joue le rôle d'une page, et son titre est stocké pour la citation.

Mode multimodal (--multimodal) : OCR des pages scannées (EasyOCR), extraction des figures,
et un passage de plus par figure avec sa description par un VLM (describe_figures.py).

Usage :
    python ingest.py --corpus ../docs/private --db rag.sqlite
    python describe_figures.py && python ingest.py --multimodal    # avec OCR et figures décrites
    python ingest.py --max-words 250 --overlap 30 --db rag_250.sqlite   # passages plus courts
"""
import argparse
import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path

# Docling n'est importé que s'il faut convertir un PDF absent du cache :
# les .md, les .txt et les PDF déjà en cache s'indexent sans lui.

MAX_WORDS = 500   # taille maximale d'un passage (modifiable avec --max-words)
OVERLAP = 50      # mots repris d'un passage au suivant quand une page est coupée


def build_converter():
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    # Tous les PDF du corpus ont une couche texte : pas besoin d'OCR.
    opts = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
    )


_converter = None


def build_mm_converter():
    """Docling pour le mode multimodal : OCR (EasyOCR, français et anglais) et images des figures.

    L'OCR ne s'applique qu'aux zones sans texte (scan, images) : les PDF à couche texte ne
    changent pas. EasyOCR plutôt que RapidOCR, dont les modèles viennent d'un site bloqué
    sur certains réseaux.
    """
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import EasyOcrOptions, PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    opts = PdfPipelineOptions(
        do_ocr=True, ocr_options=EasyOcrOptions(lang=["fr", "en"]),
        do_table_structure=True,
        generate_picture_images=True, images_scale=2.0,  # figures en ~144 dpi pour le VLM
    )
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
    )


_mm_converter = None
MIN_FIGURE_PX = 120  # figures plus petites (logos, pictogrammes) : ignorées


def side_by_side(a, b) -> bool:
    """Deux cadres Docling côte à côte : même bande verticale (recouvrement > 60 %)."""
    lo, hi = max(min(a.t, a.b), min(b.t, b.b)), min(max(a.t, a.b), max(b.t, b.b))
    overlap = max(0.0, hi - lo) / max(1e-6, min(abs(a.t - a.b), abs(b.t - b.b)))
    return overlap > 0.6 and (a.r <= b.l + 5 or b.r <= a.l + 5)


def hconcat(left, right):
    from PIL import Image

    h = max(left.height, right.height)
    out = Image.new("RGB", (left.width + right.width, h), "white")
    out.paste(left, (0, 0))
    out.paste(right, (left.width, 0))
    return out


def pdf_doc(pdf: Path, cache_dir: Path) -> dict:
    """Conversion multimodale d'un PDF, mise en cache (cache/<nom>.mm.json et cache/images/).

    Renvoie {"title": str, "pages": {page: [blocs]}, "figures": [{page, caption, heading, image}]}.
    Les tableaux restent dans le texte de leur page, en Markdown ; chaque figure est enregistrée
    en PNG avec sa page, sa légende et le titre de section en vigueur.
    """
    cache = cache_dir / (pdf.stem + ".mm.json")
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        d["pages"] = {int(k): v for k, v in d["pages"].items()}
        return d

    from docling_core.types.doc import DocItemLabel, PictureItem, TableItem

    global _mm_converter
    if _mm_converter is None:
        _mm_converter = build_mm_converter()
    doc = _mm_converter.convert(pdf).document
    img_dir = cache_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    title, heading = "", ""
    pages: dict[int, list[str]] = {}
    figures: list[dict] = []
    in_picture: set[str] = set()  # textes lus dans une figure (OCR des graduations) : hors du texte de la page
    for item, _level in doc.iterate_items():
        if not getattr(item, "prov", None):
            continue
        page = item.prov[0].page_no
        if isinstance(item, PictureItem):
            for child in item.children:
                in_picture.add(child.cref)
            img = item.get_image(doc)
            if img is None or min(img.size) < MIN_FIGURE_PX:
                continue
            caption = item.caption_text(doc).strip()
            prev = figures[-1] if figures else None
            if prev and prev["page"] == page and side_by_side(prev["_bbox"], item.prov[0].bbox) \
                    and not prev["caption"].startswith("Figure"):
                # Docling coupe en deux un graphique à deux panneaux (« avant » / « après ») :
                # on recolle les deux images, sinon chaque moitié est décrite sans l'autre.
                img = hconcat(prev["_img"], img)
                caption = " ".join(filter(None, [caption, prev["caption"]]))
                figures.pop()
            name = f"{pdf.stem}_p{page}_{len(figures) + 1}.png"
            img.save(img_dir / name)
            figures.append({"page": page, "caption": caption, "heading": heading,
                            "image": f"images/{name}", "_img": img, "_bbox": item.prov[0].bbox})
            continue
        if item.self_ref in in_picture:
            continue
        if isinstance(item, TableItem):
            text = item.export_to_markdown(doc=doc)
        else:
            if item.label in (DocItemLabel.PAGE_HEADER, DocItemLabel.PAGE_FOOTER):
                continue
            text = getattr(item, "text", "")
            if item.label in (DocItemLabel.SECTION_HEADER, DocItemLabel.TITLE):
                if item.label == DocItemLabel.TITLE and not title:
                    title = text.strip()
                heading = text.strip()
                text = "## " + text
        text = text.strip()
        if text:
            pages.setdefault(page, []).append(text)

    for fig in figures:
        del fig["_img"], fig["_bbox"]
    d = {"title": title, "pages": pages, "figures": figures}
    cache.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def figure_descriptions(pdf: Path, cache_dir: Path) -> dict[str, str]:
    """{empreinte de l'image: description} lues dans cache/figures/<nom>.json (describe_figures.py).

    On retrouve une description par le contenu de l'image, pas par son nom : les noms changent
    quand la numérotation des figures change, le contenu non.
    """
    f = cache_dir / "figures" / (pdf.stem + ".json")
    if not f.exists():
        return {}
    return {k.split("|")[0]: v["description"] for k, v in json.loads(f.read_text(encoding="utf-8")).items()}


def image_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:16]


def txt_pages(path: Path) -> dict[int, list[str]]:
    """Les pages web enregistrées en .txt comptent comme une seule page."""
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n") if b.strip()]
    return {1: blocks}


def md_sections(path: Path) -> tuple[dict[int, list[str]], dict[int, str]]:
    """Découpe un .md en sections « ## ». Renvoie ({n° de section: blocs}, {n°: titre}).

    La section 1 est l'en-tête du document. Le bloc d'en-tête YAML est retiré, sauf le titre.
    """
    text = path.read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        _, front, text = text.split("---", 2)
        for line in front.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    doc_title = meta.get("titre", path.stem)
    sections: dict[int, list[str]] = {1: []}
    titles: dict[int, str] = {1: doc_title}
    n = 1
    for line in text.splitlines():
        if line.startswith("## "):
            n += 1
            titles[n] = line[3:].strip()
            sections[n] = []
            continue
        if line.startswith("# "):
            continue  # titre du document, déjà dans titles[1]
        if line.strip():
            sections[n].append(line.strip().lstrip("#").strip() if line.startswith("###") else line.strip())
    # Chaque passage rappelle le document et la section : utile à BM25 et à la citation.
    blocks = {k: [f"## {doc_title} — {titles[k]}" if k > 1 else f"## {doc_title}"] + v
              for k, v in sections.items() if v}
    return blocks, {k: titles[k] for k in blocks}


def chunk_page(blocks: list[str], heading: str, max_words: int = MAX_WORDS,
               overlap: int = OVERLAP) -> tuple[list[str], str]:
    """Découpe une page en passages. Renvoie (passages, dernier titre vu).

    Chaque passage commence par le titre de section en vigueur au début
    du passage : cela aide la recherche quand le texte ne répète pas le sujet.
    """
    words: list[str] = []
    headings: list[str] = []  # titre en vigueur pour chaque mot
    for block in blocks:
        if block.startswith("## "):
            heading = block[3:]
        # Les lignes de séparation des tableaux Markdown (|---|---|) n'apportent rien.
        block = re.sub(r"-{3,}", "", block)
        for w in block.split():
            words.append(w)
            headings.append(heading)

    passages = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        # Si le reste de la page est court (moins de 30 % d'un passage), on le garde dans le même passage.
        if len(words) - end < max_words * 3 // 10:
            end = len(words)
        body = " ".join(words[start:end])
        title = headings[start]
        passages.append(f"[{title}] {body}" if title else body)
        if end == len(words):
            break
        start = end - overlap
    return passages, heading


def create_db(path: Path) -> sqlite3.Connection:
    path.unlink(missing_ok=True)
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE passages (
            id INTEGER PRIMARY KEY,
            doc TEXT NOT NULL,      -- nom du fichier source
            page INTEGER NOT NULL,  -- page dans le fichier PDF (1 = première), ou n° de section d'un .md
            chunk INTEGER NOT NULL, -- rang du passage dans la page
            section TEXT NOT NULL DEFAULT '', -- titre de section (.md), vide pour les PDF
            kind TEXT NOT NULL DEFAULT 'texte', -- texte (avec ses tableaux) ou figure
            asset TEXT NOT NULL DEFAULT '',     -- figure : image dans cache/ (pour l'afficher et la citer)
            text TEXT NOT NULL
        );
        -- Index plein texte ; remove_diacritics pour que « equilibrage » trouve « équilibrage ».
        CREATE VIRTUAL TABLE passages_fts USING fts5(
            text, content='passages', content_rowid='id',
            tokenize='unicode61 remove_diacritics 2'
        );
        """
    )
    return con


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=Path("../docs/private"), help="dossier des documents")
    ap.add_argument("--db", type=Path, default=Path("rag.sqlite"), help="base SQLite à créer")
    ap.add_argument("--cache", type=Path, default=Path("cache"), help="cache des conversions Docling")
    ap.add_argument("--max-words", type=int, default=MAX_WORDS, help="taille maximale d'un passage, en mots")
    ap.add_argument("--overlap", type=int, default=OVERLAP, help="recouvrement quand une page est coupée, en mots")
    ap.add_argument("--multimodal", action="store_true",
                    help="OCR des scans, figures extraites et décrites par un VLM (describe_figures.py)")
    args = ap.parse_args()

    args.cache.mkdir(exist_ok=True)
    files = sorted(
        p for p in args.corpus.iterdir()
        if p.suffix.lower() in (".pdf", ".txt") or (p.suffix.lower() == ".md" and re.match(r"\d\d_", p.name))
    )
    con = create_db(args.db)

    for f in files:
        t0 = time.time()
        suffix = f.suffix.lower()
        titles: dict[int, str] = {}
        figures: list[dict] = []
        if suffix == ".pdf" and args.multimodal:
            d = pdf_doc(f, args.cache)
            pages, figures = d["pages"], d["figures"]
            # La légende reste aussi dans le texte de sa page, comme sans --multimodal : le mode
            # multimodal ajoute des passages, il ne retire rien aux pages.
            for fig in figures:
                if fig["caption"]:
                    pages.setdefault(fig["page"], []).append(fig["caption"])
        elif suffix == ".pdf":
            pages = pdf_pages(f, args.cache)
        elif suffix == ".md":
            pages, titles = md_sections(f)
        else:
            pages = txt_pages(f)
        heading, n = "", 0
        for page in sorted(pages):
            if suffix == ".md":
                heading = ""  # une section .md ne reprend pas le titre de la précédente
            passages, heading = chunk_page(pages[page], heading, args.max_words, args.overlap)
            for i, text in enumerate(passages):
                con.execute(
                    "INSERT INTO passages (doc, page, chunk, section, text) VALUES (?, ?, ?, ?, ?)",
                    (f.name, page, i, titles.get(page, ""), text),
                )
                n += 1
        # Une figure décrite = un passage : légende + description du VLM, rattaché à sa page.
        # Sans description, la légende retourne simplement dans le texte de sa page.
        descriptions = figure_descriptions(f, args.cache) if figures else {}
        missing = 0
        for k, fig in enumerate(figures):
            desc = descriptions.get(image_hash(args.cache / fig["image"]))
            if desc is None:
                missing += 1  # sa légende est déjà dans le texte de sa page
                continue
            head = f"[Figure — {fig['heading']}] " if fig["heading"] else "[Figure] "
            text = head + (fig["caption"] or "") + "\nDescription de la figure : " + desc
            con.execute(
                "INSERT INTO passages (doc, page, chunk, section, kind, asset, text) VALUES (?, ?, ?, '', 'figure', ?, ?)",
                (f.name, fig["page"], 100 + k, fig["image"], text),
            )
            n += 1
        if missing:
            print(f"  {missing} figure(s) sans description : lancer describe_figures.py")
        con.commit()
        unit = "sections" if suffix == ".md" else "pages"
        print(f"{f.name}: {len(pages)} {unit}, {n} passages ({time.time() - t0:.0f} s)")

    con.execute("INSERT INTO passages_fts(passages_fts) VALUES ('rebuild')")
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM passages").fetchone()[0]
    print(f"Terminé : {total} passages dans {args.db}")


if __name__ == "__main__":
    main()
