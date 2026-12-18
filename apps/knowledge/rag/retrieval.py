"""Recherche dans la base du RAG : BM25, vectorielle et hybride.

- BM25 : index plein texte FTS5 créé par ingest.py.
- Vectorielle : plongements (embeddings) des passages, calculés par embed.py
  et stockés dans une table sqlite-vec ; similarité cosinus avec la question.
- Hybride : fusion des deux classements par Reciprocal Rank Fusion (RRF).
  Chaque passage reçoit la somme des 1 / (60 + rang) obtenus dans chaque liste :
  on fusionne des rangs, pas des scores, car les scores BM25 et cosinus ne
  sont pas sur la même échelle.

Toutes les fonctions renvoient des Hit, triés du meilleur au moins bon,
avec un score où « plus grand = meilleur ».
"""
import re
import sqlite3
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import sqlite_vec

# Modèles d'embeddings utilisables sur CPU et qui gèrent le français.
# Les modèles E5 attendent les préfixes « query: » et « passage: ».
MODELS = {
    "e5-small": {"name": "intfloat/multilingual-e5-small", "query": "query: ", "passage": "passage: ", "max_tokens": 512},
    "e5-base": {"name": "intfloat/multilingual-e5-base", "query": "query: ", "passage": "passage: ", "max_tokens": 512},
    "bge-m3": {"name": "BAAI/bge-m3", "query": "", "passage": "", "max_tokens": 1024},
}
DEFAULT_MODEL = "bge-m3"
MODES = ("bm25", "vector", "hybrid")
RRF_K = 60       # constante usuelle de RRF : atténue l'écart entre les premiers rangs
RRF_DEPTH = 50   # nombre de résultats de chaque liste pris en compte dans la fusion

# Mots vides : sans eux, FTS5 classe surtout sur « le », « la », « the »...
STOPWORDS = set("""
a au aux avec ce ces dans de des du elle en et est il ils je la le les leur lui ma
mais me meme mes moi mon ne nos notre nous on ou par pas pour qu que qui sa se ses
son sur ta te tes toi ton tu un une vos votre vous c d j l m n s t y est sont etre
quel quelle quels quelles comment pourquoi quoi peut faut reste apres avant
the a an and or of to in on for with is are be what which how why can does do
it its this that at by as from after before
""".split())


@dataclass
class Hit:
    id: int
    doc: str
    page: int
    chunk: int
    text: str
    score: float  # plus grand = meilleur (BM25 inversé, cosinus ou score RRF)
    kind: str = "texte"  # « texte » ou « figure » (description d'une figure par le VLM)
    asset: str = ""      # figure : chemin de l'image dans cache/


def connect(db: Path) -> sqlite3.Connection:
    """Ouvre la base et charge l'extension sqlite-vec."""
    con = sqlite3.connect(db)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)
    return con


def vec_table(model: str) -> str:
    return "passages_vec_" + re.sub(r"\W", "_", model)


# ---------------------------------------------------------------- BM25

def normalize(word: str) -> str:
    word = unicodedata.normalize("NFKD", word)
    return "".join(c for c in word if not unicodedata.combining(c)).lower()


def query_terms(question: str) -> list[str]:
    """Mots-clés de la question : sans accents, sans mots vides, sans doublons."""
    terms = []
    for w in re.findall(r"[\w-]+", question):
        n = normalize(w)
        if len(n) < 2 or n in STOPWORDS:
            continue
        terms += [p for p in n.split("-") if p and p not in STOPWORDS]
    return list(dict.fromkeys(terms))


def to_fts_query(question: str) -> str:
    """Transforme une question en requête FTS5 : mots-clés reliés par OR."""
    return " OR ".join(f'"{t}"' for t in query_terms(question))


def bm25_search(con: sqlite3.Connection, question: str, k: int) -> list[Hit]:
    query = to_fts_query(question)
    if not query:
        return []
    rows = con.execute(
        """
        SELECT p.id, p.doc, p.page, p.chunk, p.text, bm25(passages_fts) AS score, p.kind, p.asset
        FROM passages_fts JOIN passages p ON p.id = passages_fts.rowid
        WHERE passages_fts MATCH ?
        ORDER BY score  -- bm25() de FTS5 : plus petit = meilleur
        LIMIT ?
        """,
        (query, k),
    ).fetchall()
    return [Hit(*r[:5], score=-r[5], kind=r[6], asset=r[7]) for r in rows]


# ---------------------------------------------------------------- Vectoriel

class Encoder:
    """Modèle d'embeddings, chargé une seule fois (le chargement prend quelques secondes)."""

    def __init__(self, model: str = DEFAULT_MODEL):
        from sentence_transformers import SentenceTransformer  # import lent : seulement si besoin

        self.model = model
        self.cfg = MODELS[model]
        self.st = SentenceTransformer(self.cfg["name"], device="cpu")
        self.st.max_seq_length = self.cfg["max_tokens"]

    def encode(self, texts: list[str], kind: str, batch_size: int = 16, progress: bool = False):
        """kind = « query » ou « passage ». Vecteurs normalisés : cosinus = produit scalaire."""
        prefix = self.cfg[kind]
        return self.st.encode(
            [prefix + t for t in texts], batch_size=batch_size,
            normalize_embeddings=True, show_progress_bar=progress, convert_to_numpy=True,
        ).astype("float32")


def fetch_hits(con: sqlite3.Connection, scored: list[tuple[int, float]]) -> list[Hit]:
    """Complète une liste (id, score) avec le document, la page et le texte."""
    if not scored:
        return []
    ids = [i for i, _ in scored]
    rows = con.execute(
        f"SELECT id, doc, page, chunk, text, kind, asset FROM passages WHERE id IN ({','.join('?' * len(ids))})", ids
    ).fetchall()
    by_id = {r[0]: r for r in rows}
    return [Hit(*by_id[i][:5], score=s, kind=by_id[i][5], asset=by_id[i][6]) for i, s in scored]


def vector_search(con: sqlite3.Connection, encoder: Encoder, question: str, k: int) -> list[Hit]:
    q = encoder.encode([question], "query")[0]
    rows = con.execute(
        f"""
        SELECT rowid, distance FROM {vec_table(encoder.model)}
        WHERE embedding MATCH ? AND k = ?
        ORDER BY distance
        """,
        (q.tobytes(), k),
    ).fetchall()
    return fetch_hits(con, [(i, 1.0 - d) for i, d in rows])  # distance cosinus -> similarité


# ---------------------------------------------------------------- Hybride

def hybrid_search(con: sqlite3.Connection, encoder: Encoder, question: str, k: int) -> list[Hit]:
    rrf: dict[int, float] = {}
    for hits in (bm25_search(con, question, RRF_DEPTH), vector_search(con, encoder, question, RRF_DEPTH)):
        for rank, h in enumerate(hits, 1):
            rrf[h.id] = rrf.get(h.id, 0.0) + 1.0 / (RRF_K + rank)
    best = sorted(rrf.items(), key=lambda x: x[1], reverse=True)[:k]
    return fetch_hits(con, best)


def search_multimodal(con: sqlite3.Connection, question: str, mode: str, k_text: int = 5, k_fig: int = 2,
                      encoder: Encoder | None = None) -> tuple[list[Hit], list[Hit]]:
    """Deux canaux : les k_text meilleurs passages de texte et, à part, les k_fig meilleures figures.

    Mélangées au texte, les descriptions de figures (longues, pleines de « vitesse vibratoire »,
    « mm/s »...) évinçaient de bons passages de texte. Avec deux canaux, le texte se classe
    comme sans figures, et le LLM reçoit en plus les figures les plus proches de la question.
    """
    hits = search(con, question, mode, 4 * (k_text + k_fig) + 20, encoder)
    text = [h for h in hits if h.kind != "figure"][:k_text]
    figs = [h for h in hits if h.kind == "figure"][:k_fig]
    return text, figs


def search(con: sqlite3.Connection, question: str, mode: str, k: int, encoder: Encoder | None = None) -> list[Hit]:
    if mode == "bm25":
        return bm25_search(con, question, k)
    if encoder is None:
        raise ValueError(f"le mode {mode} demande un Encoder")
    if mode == "vector":
        return vector_search(con, encoder, question, k)
    if mode == "hybrid":
        return hybrid_search(con, encoder, question, k)
    raise ValueError(f"mode inconnu : {mode}")
