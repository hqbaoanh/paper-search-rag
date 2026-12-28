import numpy as np
import psycopg

from papers.ingest import DATABASE_URL


def main():

    data = np.load("data/embeddings.npz")
    ids = data["ids"]
    vectors = data["vectors"]

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.executemany(
                "UPDATE papers SET vector = %s, embedded_at = now() WHERE arxiv_id = %s AND vector IS NULL ",
                list(zip(vectors.tolist(), ids.tolist())),
            )
        conn.commit()
        print(conn.execute("SELECT count(*), count(vector) FROM papers").fetchone())


if __name__ == "__main__":
    main()
