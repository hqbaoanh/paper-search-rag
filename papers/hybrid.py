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


def load():
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            "SELECT arxiv_id, title, abstract, vector FROM papers WHERE vector IS NOT NULL ORDER BY arxiv_id"
        ).fetchall()

    papers = [r[:3] for r in rows]
    keyword = build_keyword([f"{r[1]}. {r[2]}" for r in papers])
    vectors = np.array([r[3] for r in rows], dtype="float32")

    model = SentenceTransformer(MODEL)

    return model, keyword, vectors, papers


def search(model, query, keyword, vectors):
    q = model.encode(query, normalize_embeddings=True)
    by_vector = top_k(q, vectors, 50)[0].tolist()
    by_keyword = keyword_search(keyword, query, 50)
    hybrid = rrf([by_vector, by_keyword], 50)

    return by_vector, by_keyword, hybrid


def main():
    query = sys.argv[1]
    model, keyword, vectors, papers = load()
    by_vector, by_keyword, hybrid = search(
        model=model, query=query, keyword=keyword, vectors=vectors
    )

    for name, found in [
        ("vector", by_vector),
        ("keyword", by_keyword),
        ("hybrid", hybrid),
    ]:
        print(f"\n{name}")
        for i in found[:5]:
            print("  ", papers[i][1])


if __name__ == "__main__":
    main()
