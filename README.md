# Paper Search RAG

A search engine for arXiv papers in math, statistics and machine learning that I'm
building. You ask a question or paste a paragraph, and it finds the papers closest in
meaning and writes a short answer that cites them.

I wanted this after a research job where I spent a summer pulling publication records.
Keyword search kept missing papers I knew were related, because the same idea shows up
under different names. If you search "how unequally something is spread across a
population" you should get papers on the Gini coefficient, and with keywords you don't.

Right now only the database is set up. The rest of stage 1 is listed below and I'm
adding it piece by piece.

## What works

Postgres runs in Docker with a `papers` table keyed on the arXiv id, so loading the
same paper twice updates it and never duplicates it.

## What's next

Stage 1, in this order:

- Load arXiv metadata into Postgres, with tests and CI
- Embed the abstracts and build a FAISS index
- A FastAPI endpoint for search
- Answers written from the retrieved abstracts, with citations
- A small React page
- A Docker image and a latency benchmark

After that I want to fine-tune the embedding model myself and check it against plain
keyword search, then replace FAISS with an index I write in C++.

## Running it

You need Python 3.12 or newer and Docker.

```bash
docker compose up -d                
pip install -r requirements.txt
```

## Data

The metadata comes from arXiv. I only store titles, abstracts and metadata, and every
result links back to the paper on arXiv.

