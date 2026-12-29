import threading
from contextlib import asynccontextmanager

import faiss
import psycopg
from fastapi import FastAPI, HTTPException, Query
from psycopg_pool import ConnectionPool

from papers import cache
from papers.answer import answer_question
from papers.ingest import DATABASE_URL
from papers.vectors import load_vectors

live = {}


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

        def refresh():
            with pool.connection() as conn:
                newest = conn.execute("SELECT max(embedded_at) FROM papers").fetchone()[0]
                if live and newest == live["newest"]:
                    return
                ids, vectors = load_vectors(conn)
            live["data"] = (ids, build_index(vectors))
            live["newest"] = newest

        refresh()

        def search(q, k):
            ids, index = live["data"]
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
        stop = threading.Event()

        def keep_fresh():
            while not stop.wait(30):
                try:
                    refresh()
                except psycopg.Error as e:
                    print("refresh failed:", e)

        threading.Thread(target=keep_fresh, daemon=True).start()
        yield
        stop.set()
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

    key = cache.make_key(q, live.get("newest"))
    saved = cache.get(key)
    if saved:
        return saved

    results = app.state.search(q, 5)
    found = [(r["arxiv_id"], r["title"], r["abstract"]) for r in results]
    result = answer_question(q, found)
    ret = {"query": q, **result, "papers": results}
    if result["reason"] is None:
        cache.put(key, ret)
    return ret
