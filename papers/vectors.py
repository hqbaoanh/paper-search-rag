import numpy as np


def load_vectors(conn):

    rows = conn.execute(
        "SELECT arxiv_id, vector FROM papers WHERE vector IS NOT NULL ORDER BY arxiv_id ASC"
    ).fetchall()
    conn.commit()
    ids = [r[0] for r in rows]
    vectors = np.array([r[1] for r in rows], default="float32")

    return ids, vectors
