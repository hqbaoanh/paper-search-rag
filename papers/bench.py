import time

import faiss
import numpy as np
import psycopg

from papers.ingest import DATABASE_URL

K = 10


def recalls(found, truth):
    scores = []
    for f, t in zip(found, truth):
        scores.append(len(set(f) & set(t)) / K)
    return np.array(scores)


def timed_search(index, queries):
    found = []
    start = time.perf_counter()
    for i in range(len(queries)):
        _, ids = index.search(queries[i : i + 1], K)
        found.append(ids[0])
    ms = (time.perf_counter() - start) * 1000 / len(queries)
    return np.array(found), ms


def short_queries(ids):
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    with psycopg.connect(DATABASE_URL) as conn:
        titles = dict(conn.execute("SELECT arxiv_id, title FROM papers").fetchall())
    texts = [" ".join(titles[str(i)].split()[:4]) for i in ids]
    return SentenceTransformer(MODEL).encode(texts, normalize_embeddings=True)


def main():
    data = np.load("data/embeddings.npz")
    ids, vectors = data["ids"], data["vectors"]
    order = np.random.default_rng(0).permutation(len(vectors))
    held_out, rest = order[:500], order[500:]

    query_sets = {"whole paper": vectors[held_out], "short query": short_queries(ids[held_out])}

    faiss.omp_set_num_threads(1)
    flat = faiss.IndexFlatIP(384)
    flat.add(vectors[rest])
    hnsw = faiss.IndexHNSWFlat(384, 32, faiss.METRIC_INNER_PRODUCT)
    hnsw.hnsw.efConstruction = 200
    hnsw.add(vectors[rest])

    for name, queries in query_sets.items():
        truth, ms = timed_search(flat, queries)
        print(f"\n{name}\nexact         {ms:.3f} ms")
        for ef in [20, 50, 100, 200, 400]:
            hnsw.hnsw.efSearch = ef
            found, ms = timed_search(hnsw, queries)
            r = recalls(found, truth)
            bad = np.mean(r < 0.5)
            print(f"efSearch {ef:3d}  recall {r.mean():.3f}  bad {bad:.3f}  {ms:.3f} ms")


if __name__ == "__main__":
    main()
