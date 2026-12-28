from contextlib import asynccontextmanager

import faiss
from fastapi import FastAPI, HTTPException, Query
from psycopg_pool import ConnectionPool

from papers.answer import answer_question
from papers.ingest import DATABASE_URL
from papers.vectors import load_vectors


def build_index(vectors):
    index = faiss.IndexHNSWFlat(384, 32, faiss.METRIC_INNER_PRODUCT)
    index.hnsw.efConstruction = 200
    index.add(vectors)
    index.hnsw.efSearch = 200  # benchmark choice 0.996 recall on short queries
    return index


@asynccontextmanager
async def lifespan(app):
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    model = SentenceTransformer(MODEL)

    with ConnectionPool(DATABASE_URL) as pool:
        with pool.connection() as conn:
            ids, vectors = load_vectors(conn)
        index = build_index(vectors)

        def search(q, k):
            vector = model.encode([q], normalize_embeddings=True)
            scores, positions = index.search(vector, k)
            found = [str(ids[i]) for i in positions[0]]
            with pool.connection() as conn:
                rows = conn.execute(
                    "SELECT arxiv_id, title, abstract FROM papers WHERE arxiv_id = ANY(%s)",
                    (found,),
                ).fetchall()

            papers = {arxiv_id: (title, abstract) for arxiv_id, title, abstract in rows}
            return [
                {
                    "arxiv_id": i,
                    "title": papers[i][0],
                    "abstract": papers[i][1],
                    "score": round(float(s), 3),
                }
                for i, s in zip(found, scores[0])
            ]

        app.state.search = search
        yield
        app.state.search = None


app = FastAPI(lifespan=lifespan)
app.state.search = None


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    if app.state.search is None:
        raise HTTPException(503, "still loading")
    return {"status": "ready"}


@app.get("/search")
def search(q: str = Query(min_length=2, max_length=300), k: int = Query(10, ge=1, le=100)):
    if app.state.search is None:
        raise HTTPException(503, "still loading")
    return {"query": q, "results": app.state.search(q, k)}


@app.get("/ask")
def ask_papers(q: str = Query(min_length=2, max_length=300)):
    if app.state.search is None:
        raise HTTPException(503, "still loading")
    results = app.state.search(q, 5)
    found = [(r["arxiv_id"], r["title"], r["abstract"]) for r in results]
    return {"query": q, **answer_question(q, found), "papers": results}
