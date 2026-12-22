import numpy as np
import psycopg
from sentence_transformers import SentenceTransformer

from papers.ingest import DATABASE_URL

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            "SELECT arxiv_id, title, abstract FROM papers ORDER BY arxiv_id"
        ).fetchall()

    ids = [r[0] for r in rows]
    texts = [f"{r[1]}.{r[2]}" for r in rows]

    model = SentenceTransformer(MODEL)
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

    np.savez("data/embeddings.npz", ids=np.array(ids), vectors=vectors, model=MODEL)
    print(vectors.shape)


if __name__ == "__main__":
    main()
