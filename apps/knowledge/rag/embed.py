"""Calcul des embeddings des passages pour la recherche vectorielle.

Lit les passages créés par ingest.py, les encode avec un modèle multilingue
sur CPU et les stocke dans une table sqlite-vec de la même base
(une table par modèle : on peut comparer plusieurs modèles).

À relancer après chaque ingest.py, qui recrée la base.

Les passages faits surtout de chiffres (tableaux de graissage, de résistances,
schémas de branchement « L1 L2 L3 5 2 8 ») restent hors de l'index vectoriel :
leurs vecteurs ressemblent à tout et passaient devant les bonnes réponses.
Les passages très courts (page de couverture, page « contactez-nous ») aussi,
pour la même raison. BM25 les trouve toujours (utile pour chercher une valeur précise).

Usage :
    python embed.py                    # modèle par défaut (bge-m3)
    python embed.py --model e5-small   # modèle plus léger, pour comparer
"""
import argparse
import re
import sys
import time
from pathlib import Path

from retrieval import DEFAULT_MODEL, MODELS, Encoder, connect, vec_table

MAX_NUMERIC = 0.5  # au-delà de cette part de « mots » sans lettre, un passage est un tableau de chiffres
MIN_WORDS = 30     # en dessous, un passage est une page presque vide (couverture, contacts)


def body_words(text: str) -> list[str]:
    """Mots du passage, titre entre crochets exclu."""
    return re.sub(r"^\[[^\]]*\]\s*", "", text).split()


def numeric_ratio(text: str) -> float:
    """Part des mots sans aucune lettre (nombres, « | », symboles)."""
    words = body_words(text)
    return sum(1 for w in words if not re.search(r"[^\W\d_]", w)) / max(len(words), 1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, default=Path("rag.sqlite"))
    ap.add_argument("--model", choices=MODELS, default=DEFAULT_MODEL)
    ap.add_argument("--batch", type=int, default=16)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    con = connect(args.db)
    rows = con.execute("SELECT id, text FROM passages ORDER BY id").fetchall()
    total = len(rows)
    rows = [(pid, t) for pid, t in rows if numeric_ratio(t) <= MAX_NUMERIC and len(body_words(t)) >= MIN_WORDS]
    print(f"{total - len(rows)} passages laissés hors de l'index vectoriel (tableaux de chiffres, pages presque vides)")
    print(f"{len(rows)} passages à encoder avec {MODELS[args.model]['name']}")

    t0 = time.time()
    enc = Encoder(args.model)
    print(f"Modèle chargé ({time.time() - t0:.0f} s)")

    # Les passages plus longs que la limite du modèle sont tronqués : la fin n'est pas vue.
    tok = enc.st.tokenizer
    limit = enc.cfg["max_tokens"]
    lengths = [len(tok(MODELS[args.model]["passage"] + t)["input_ids"]) for _, t in rows]
    too_long = sum(n > limit for n in lengths)
    print(f"Longueur des passages : médiane {sorted(lengths)[len(lengths) // 2]} tokens, "
          f"{too_long} sur {len(rows)} tronqués à {limit} tokens")

    t0 = time.time()
    vectors = enc.encode([t for _, t in rows], "passage", batch_size=args.batch, progress=True)
    print(f"Encodage : {time.time() - t0:.0f} s")

    table = vec_table(args.model)
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"CREATE VIRTUAL TABLE {table} USING vec0("
                f"embedding float[{vectors.shape[1]}] distance_metric=cosine)")
    con.executemany(f"INSERT INTO {table}(rowid, embedding) VALUES (?, ?)",
                    [(pid, v.tobytes()) for (pid, _), v in zip(rows, vectors)])
    con.commit()
    print(f"Terminé : {len(rows)} vecteurs de dimension {vectors.shape[1]} dans la table {table}")


if __name__ == "__main__":
    main()
