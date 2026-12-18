"""Ingestion du corpus RAG.

Convertit les documents du corpus avec Docling, les découpe en passages
(500 mots au plus par défaut, sans jamais couper entre deux pages pour garder
une citation exacte) et les stocke dans une base SQLite avec un index FTS5.

Documents lus : .pdf et .txt du dossier du corpus, et .md dont le nom commence par
deux chiffres (fiches rédigées en Markdown). Un .md est découpé par section « ## » :
une section joue le rôle d'une page, et son titre est stocké pour la citation.

Usage :
    python ingest.py --corpus ../docs/private --db rag.sqlite
    python ingest.py --max-words 250 --overlap 30 --db rag_250.sqlite   # passages plus courts
"""
import argparse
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


def pdf_pages(pdf: Path, cache_dir: Path) -> dict[int, list[str]]:
    """Renvoie {numéro de page PDF: [blocs de texte]} ; met le résultat en cache."""
    cache = cache_dir / (pdf.stem + ".pages.json")
    if cache.exists():
        return {int(k): v for k, v in json.loads(cache.read_text(encoding="utf-8")).items()}

    from docling_core.types.doc import DocItemLabel, TableItem

    global _converter
    if _converter is None:
        _converter = build_converter()
    doc = _converter.convert(pdf).document
    pages: dict[int, list[str]] = {}
    for item, _level in doc.iterate_items():
        if not getattr(item, "prov", None):
            continue
        page = item.prov[0].page_no  # 1 = première page du fichier PDF
        if isinstance(item, TableItem):
            text = item.export_to_markdown(doc=doc)
        else:
            if item.label in (DocItemLabel.PAGE_HEADER, DocItemLabel.PAGE_FOOTER):
                continue  # en-têtes et pieds de page répétés : du bruit pour BM25
            text = getattr(item, "text", "")
            if item.label in (DocItemLabel.SECTION_HEADER, DocItemLabel.TITLE):
                text = "## " + text
        text = text.strip()
        if text:
            pages.setdefault(page, []).append(text)

    cache.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    return pages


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
        if suffix == ".pdf":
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
        con.commit()
        unit = "sections" if suffix == ".md" else "pages"
        print(f"{f.name}: {len(pages)} {unit}, {n} passages ({time.time() - t0:.0f} s)")

    con.execute("INSERT INTO passages_fts(passages_fts) VALUES ('rebuild')")
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM passages").fetchone()[0]
    print(f"Terminé : {total} passages dans {args.db}")


if __name__ == "__main__":
    main()
