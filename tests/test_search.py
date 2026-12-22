import faiss
import numpy as np

from papers.search import top_k


def unit_vectors(n, seed):
    x = np.random.default_rng(seed).normal(size=(n, 384)).astype("float32")
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def test_best_match_comes_first():
    vectors = np.array([[1, 0], [0, 1], [0.6, 0.8]], dtype="float32")
    ids, _ = top_k(np.array([0, 1], dtype="float32"), vectors, 2)
    assert ids.tolist() == [1, 2]


def test_matches_faiss():
    vectors, queries = unit_vectors(2000, 0), unit_vectors(20, 1)
    index = faiss.IndexFlatIP(384)
    index.add(vectors)
    _, expected = index.search(queries, 10)
    for q, want in zip(queries, expected):
        ids, _ = top_k(q, vectors, 10)
        assert ids.tolist() == want.tolist()
