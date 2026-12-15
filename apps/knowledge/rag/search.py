"""Recherche interactive dans la base du RAG (BM25, vectorielle ou hybride).

Affiche la requête FTS5 tirée de la question, puis les meilleurs passages
avec leur document, leur page et leur score. Les mots de la question présents
dans le passage sont entre [crochets] : en recherche vectorielle, un passage
peut remonter sans aucun mot commun avec la question.

Usage :
    python search.py "Quelle limite de vibration à vide ?"
    python search.py --mode bm25 -k 10 "le palier chauffe"
    python search.py                     # mode interactif (ligne vide pour quitter)
"""
import argparse
import re
import sys
from pathlib import Path

from retrieval import DEFAULT_MODEL, MODELS, MODES, Encoder, connect, normalize, query_terms, search, to_fts_query


def highlight(text: str, terms: set[str], n_words: int = 60) -> str:
    """Début du passage, avec les mots de la question entre [crochets]."""
    words = text.split()[:n_words]
    out = [f"[{w}]" if normalize(re.sub(r"\W", "", w)) in terms else w for w in words]
    return " ".join(out) + (" …" if len(text.split()) > n_words else "")


def show(con, question: str, mode: str, k: int, encoder) -> None:
    print(f"Requête FTS5 : {to_fts_query(question) or '(vide : que des mots vides)'}")
    hits = search(con, question, mode, k, encoder)
    if not hits:
        print("Aucun résultat.")
    terms = set(query_terms(question))
    for rank, h in enumerate(hits, 1):
        print(f"\n{rank:2}. {h.score:8.3f}  {h.doc}  p.{h.page} (passage {h.chunk})")
        print(f"    {highlight(h.text, terms)}")
    print()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("question", nargs="*", help="question (sinon mode interactif)")
    ap.add_argument("--db", type=Path, default=Path("rag.sqlite"))
    ap.add_argument("--mode", choices=MODES, default="vector")
    ap.add_argument("--model", choices=MODELS, default=DEFAULT_MODEL, help="modèle d'embeddings")
    ap.add_argument("-k", type=int, default=5, help="nombre de passages affichés")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    con = connect(args.db)
    encoder = Encoder(args.model) if args.mode != "bm25" else None
    if args.question:
        show(con, " ".join(args.question), args.mode, args.k, encoder)
        return
    while question := input("Question > ").strip():
        show(con, question, args.mode, args.k, encoder)


if __name__ == "__main__":
    main()
