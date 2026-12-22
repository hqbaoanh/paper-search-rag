import sys

import numpy as np
import psycopg

from papers.ingest import DATABASE_URL


def top_k(query, vectors, k):
    scores = vectors @ query
    best = np.argsort(-scores)[:k]
    return best, scores[best]


def main():
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    data = np.load("data/embeddings.npz")  # load the saved file
    ids, vectors = data["ids"], data["vectors"]

    model = SentenceTransformer(MODEL)
    query = model.encode(sys.argv[1], normalize_embeddings=True)
    best, scores = top_k(query, vectors, 5)

    with psycopg.connect(DATABASE_URL) as conn:
        for i, score in zip(best, scores):
            row = conn.execute(
                "SELECT title FROM papers WHERE arxiv_id = %s", (str(ids[i]),)
            ).fetchone()
            print(f"{score:.3f}  {ids[i]}  {row[0]}")


if __name__ == "__main__":
    main()
