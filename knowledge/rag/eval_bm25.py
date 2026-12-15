"""Évaluation de la recherche BM25 (SQLite FTS5) sur le jeu de questions test.

Pour chaque question, on cherche les k meilleurs passages et on regarde si
l'une des pages attendues (document + page PDF) est dans le top 3 et le top 5.

Usage :
    python eval_bm25.py --db rag.sqlite --questions eval/questions_test_v0.csv
    python eval_bm25.py ... --lang en    # utilise la colonne question_en
"""
import argparse
import csv
import re
import sqlite3
import unicodedata
from pathlib import Path

# Mots vides : sans eux, FTS5 classe surtout sur « le », « la », « the »...
STOPWORDS = set("""
a au aux avec ce ces dans de des du elle en et est il ils je la le les leur lui ma
mais me meme mes moi mon ne nos notre nous on ou par pas pour qu que qui sa se ses
son sur ta te tes toi ton tu un une vos votre vous c d j l m n s t y est sont etre
quel quelle quels quelles comment pourquoi quoi peut faut reste apres avant
the a an and or of to in on for with is are be what which how why can does do
it its this that at by as from after before
""".split())


def normalize(word: str) -> str:
    word = unicodedata.normalize("NFKD", word)
    return "".join(c for c in word if not unicodedata.combining(c)).lower()


def to_fts_query(question: str) -> str:
    """Transforme une question en requête FTS5 : mots-clés reliés par OR."""
    words = re.findall(r"[\w-]+", question)
    terms = []
    for w in words:
        n = normalize(w)
        if len(n) < 2 or n in STOPWORDS:
            continue
        for part in n.split("-"):
            if part and part not in STOPWORDS:
                terms.append(f'"{part}"')
    return " OR ".join(dict.fromkeys(terms))  # sans doublons, ordre conservé


def search(con: sqlite3.Connection, question: str, k: int):
    query = to_fts_query(question)
    if not query:
        return []
    return con.execute(
        """
        SELECT p.doc, p.page, bm25(passages_fts) AS score, substr(p.text, 1, 90)
        FROM passages_fts JOIN passages p ON p.id = passages_fts.rowid
        WHERE passages_fts MATCH ?
        ORDER BY score  -- bm25() de FTS5 : plus petit = meilleur
        LIMIT ?
        """,
        (query, k),
    ).fetchall()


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
    ap.add_argument("-v", "--verbose", action="store_true", help="affiche le top 5 de chaque question")
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    with args.questions.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    source_col = next(c for c in rows[0] if c.startswith("sources_attendues"))
    q_col = "question" if args.lang == "fr" else "question_en"

    hits3 = hits5 = rr_sum = evaluated = 0
    print(f"{'id':4} {'type':13} {'@3':3} {'@5':3} {'rang':4}  meilleur résultat")
    for row in rows:
        expected = parse_expected(row[source_col])
        results = search(con, row[q_col], 10)
        top = [(doc, page) for doc, page, _, _ in results]
        best = f"{top[0][0][:28]} p.{top[0][1]}" if top else "(aucun résultat)"

        if not expected:  # question sans réponse : on regarde juste ce qui remonte
            print(f"{row['id']:4} {row['type']:13} {'-':3} {'-':3} {'-':4}  {best}  (abstention attendue)")
        else:
            rank = next((i + 1 for i, t in enumerate(top) if t in expected), None)
            h3, h5 = rank is not None and rank <= 3, rank is not None and rank <= 5
            hits3 += h3
            hits5 += h5
            rr_sum += 1 / rank if rank else 0
            evaluated += 1
            print(f"{row['id']:4} {row['type']:13} {'oui' if h3 else 'non':3} {'oui' if h5 else 'non':3} "
                  f"{rank or '>10':4}  {best}")

        if args.verbose:
            for doc, page, score, snippet in results[:5]:
                print(f"        {score:7.2f}  {doc[:30]} p.{page}  {snippet!r}")

    print(f"\nRecall@3 = {hits3}/{evaluated} = {hits3 / evaluated:.0%}")
    print(f"Recall@5 = {hits5}/{evaluated} = {hits5 / evaluated:.0%}")
    print(f"MRR@10   = {rr_sum / evaluated:.2f}")


if __name__ == "__main__":
    main()
