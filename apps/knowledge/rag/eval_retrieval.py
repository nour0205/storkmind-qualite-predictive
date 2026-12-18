"""Évaluation de la recherche du RAG (BM25, vectorielle, hybride) sur un jeu de questions test.

Pour chaque question et chaque mode, on cherche les 10 meilleurs passages et on
note le rang de la première page attendue (document + page PDF).
Recall@3 / Recall@5 : part des questions dont une page attendue est dans le top 3 / 5.
MRR@10 : moyenne de 1 / rang (0 si absente du top 10).
Si la base contient des figures décrites (ingest.py --multimodal), la recherche a deux canaux
(retrieval.search_multimodal) : le rang et le Recall portent sur les passages de texte, et
Fig@2 (questions de type « figure ») donne la part des questions dont une figure de la page
attendue est parmi les 2 figures remontées. Le Recall ne suffit pas pour ces questions : la page
peut remonter grâce à son texte, alors que la réponse n'est lisible que dans la figure.

La colonne « cos1 » donne la similarité cosinus du meilleur passage en recherche
vectorielle : c'est un candidat pour décider de s'abstenir (question Q10).

Usage :
    python eval_retrieval.py --questions eval/questions_test_fr_v0.csv              # les 3 modes
    python eval_retrieval.py --mode bm25 --questions eval/questions_test_v0.csv --lang en
    python eval_retrieval.py --model bge-m3 -v    # -v : top 5 de chaque question et de chaque mode
"""
import argparse
import csv
import sys
from pathlib import Path

from retrieval import DEFAULT_MODEL, MODELS, MODES, Encoder, connect, search, search_multimodal

K = 10
K_FIG = 2  # figures données au LLM en plus des passages de texte


def parse_expected(field: str) -> set[tuple[str, int]]:
    expected = set()
    for item in filter(None, field.split("|")):
        doc, page = item.rsplit(":", 1)
        expected.add((doc.strip(), int(page)))
    return expected


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, default=Path("rag.sqlite"))
    ap.add_argument("--questions", type=Path, default=Path("eval/questions_test_v0.csv"))
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    ap.add_argument("--mode", choices=MODES + ("all",), default="all")
    ap.add_argument("--model", choices=MODELS, default=DEFAULT_MODEL, help="modèle d'embeddings")
    ap.add_argument("-v", "--verbose", action="store_true", help="affiche le top 5 de chaque question")
    args = ap.parse_args()
    # La console Windows (cp1252) ne sait pas afficher « Ω » et plante en mode -v.
    sys.stdout.reconfigure(encoding="utf-8")

    modes = MODES if args.mode == "all" else (args.mode,)
    con = connect(args.db)
    encoder = Encoder(args.model) if modes != ("bm25",) else None
    with args.questions.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    source_col = next(c for c in rows[0] if c.startswith("sources_attendues"))
    q_col = "question" if args.lang == "fr" else "question_en"

    print(f"Questions : {args.questions}  ({args.lang})   embeddings : {args.model if encoder else '-'}")
    print(f"Rang de la première bonne page (>10 = absente du top 10)\n")
    print(f"{'id':4} {'type':13} " + " ".join(f"{m:>7}" for m in modes) + ("    cos1" if encoder else ""))

    stats = {m: {"h3": 0, "h5": 0, "rr": 0.0, "f5": 0} for m in modes}
    evaluated = n_fig = 0
    for row in rows:
        expected = parse_expected(row[source_col])
        question = row[q_col]
        results, figs = {}, {}
        for m in modes:
            results[m], figs[m] = search_multimodal(con, question, m, K, K_FIG, encoder)
        cos1 = ""
        if encoder:
            top_vec = results["vector"] if "vector" in results else search(con, question, "vector", 1, encoder)
            cos1 = f"{top_vec[0].score:8.3f}" if top_vec else "       -"

        cells = []
        for m in modes:
            if not expected:
                cells.append("-")
                continue
            rank = next((i + 1 for i, h in enumerate(results[m]) if (h.doc, h.page) in expected), None)
            stats[m]["h3"] += rank is not None and rank <= 3
            stats[m]["h5"] += rank is not None and rank <= 5
            stats[m]["rr"] += 1 / rank if rank else 0
            fig = row["type"] == "figure" and any((h.doc, h.page) in expected for h in figs[m])
            stats[m]["f5"] += fig
            cells.append((str(rank) if rank else ">10") + ("*" if fig else ""))
        evaluated += bool(expected)
        n_fig += row["type"] == "figure"
        note = "  (abstention attendue)" if not expected else ""
        print(f"{row['id']:4} {row['type']:13} " + " ".join(f"{c:>7}" for c in cells) + cos1 + note)

        if args.verbose:
            for m in modes:
                print(f"     {m} :")
                for h in results[m][:5] + figs[m]:
                    tag = "[fig] " if h.kind == "figure" else ""
                    print(f"        {h.score:8.3f}  {h.doc[:30]} p.{h.page}  {tag}{h.text[:80]!r}")

    if not evaluated:
        return
    print(f"\n{'':13} " + " ".join(f"{m:>7}" for m in modes))
    for label, key in (("Recall@3", "h3"), ("Recall@5", "h5")):
        print(f"{label:13} " + " ".join(f"{stats[m][key] / evaluated:>7.0%}" for m in modes))
    print(f"{'MRR@10':13} " + " ".join(f"{stats[m]['rr'] / evaluated:>7.2f}" for m in modes))
    if n_fig:
        print(f"{'Fig@2':13} " + " ".join(f"{stats[m]['f5'] / n_fig:>7.0%}" for m in modes))
    print(f"({evaluated} questions évaluées ; * = figure de la page attendue parmi les 2 figures remontées)")


if __name__ == "__main__":
    main()
