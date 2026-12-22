import time

import faiss
import numpy as np

K = 10


def recall(found, truth):
    hits = 0
    for f, t in zip(found, truth):
        hits += len(set(f) & set(t))
    return hits / truth.size


def timed_search(index, queries):
    found = []
    start = time.perf_counter()
    for i in range(len(queries)):
        _, ids = index.search(queries[i : i + 1], K)
        found.append(ids[0])
    ms = (time.perf_counter() - start) * 1000 / len(queries)
    return np.array(found), ms


def main():
    faiss.omp_set_num_threads(1)
    vectors = np.load("data/embeddings.npz")["vectors"]
    order = np.random.default_rng(0).permutation(len(vectors))
    queries, vectors = vectors[order[:500]], vectors[order[500:]]

    flat = faiss.IndexFlatIP(384)
    flat.add(vectors)
    truth, ms = timed_search(flat, queries)
    print(f"exact         recall 1.000  {ms:.3f} ms")

    hnsw = faiss.IndexHNSWFlat(384, 32, faiss.METRIC_INNER_PRODUCT)
    hnsw.hnsw.efConstruction = 200
    hnsw.add(vectors)

    for ef in [10, 20, 50, 100, 200]:
        hnsw.hnsw.efSearch = ef
        found, ms = timed_search(hnsw, queries)
        print(f"efSearch {ef:3d}  recall {recall(found, truth):.3f}  {ms:.3f} ms")


if __name__ == "__main__":
    main()
