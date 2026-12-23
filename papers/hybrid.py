import sys

import bm25s
import numpy as np
import psycopg

from papers.ingest import DATABASE_URL
from papers.search import top_k


def build_keyword(texts):
    index = bm25s.BM25()
    index.index(bm25s.tokenize(texts, stopwords="en", show_progress=False), show_progress=False)
    return index


def keyword_search(index, query, k):
    tokens = bm25s.tokenize(query, stopwords="en", show_progress=False)
    positions, scores = index.retrieve(tokens, k=k, show_progress=False)
    return [int(p) for p, s in zip(positions[0], scores[0]) if s > 0]


def rrf(lists, k):
    scores = {}
    for ranked in lists:
        for rank, i in enumerate(ranked, start=1):
            scores[i] = scores.get(i, 0) + 1 / (60 + rank)
    return sorted(scores, key=scores.get, reverse=True)[:k]


def main():
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("SELECT title, abstract FROM papers ORDER BY arxiv_id").fetchall()
    titles = [r[0] for r in rows]
    keyword = build_keyword([f"{r[0]}. {r[1]}" for r in rows])
    vectors = np.load("data/embeddings.npz")["vectors"]

    query = sys.argv[1]
    q = SentenceTransformer(MODEL).encode(query, normalize_embeddings=True)
    by_vector = top_k(q, vectors, 50)[0].tolist()
    by_keyword = keyword_search(keyword, query, 50)

    for name, found in [
        ("vector", by_vector),
        ("keyword", by_keyword),
        ("hybrid", rrf([by_vector, by_keyword], 5)),
    ]:
        print(f"\n{name}")
        for i in found[:5]:
            print("  ", titles[i])


if __name__ == "__main__":
    main()
