# Paper Search RAG

Search for arXiv papers in math, statistics and machine learning by meaning, not only by
keyword. It covers about 14,500 papers and runs as a small API.

I got the idea from a research job where I spent a summer pulling publication records.
Keyword search kept missing papers I knew were related, because the same idea shows up
under different names.

Search works. Answers written by an LLM from the papers it finds are next.

## How it works

Paper metadata is loaded into Postgres in batches, and running the load again never creates
duplicates. Each title and abstract becomes a vector (`all-MiniLM-L6-v2`), and FastAPI
serves the search from a FAISS HNSW index. There is also a hybrid search that adds BM25
keyword matching, which only runs from the command line for now.

## Results

HNSW is faster than checking every paper, but it can miss some. This is how many of the true
top 10 it finds on 500 short queries:

| Search | Recall@10 | Time per query |
| --- | --- | --- |
| Exact | 1.000 | 0.31 ms |
| HNSW, efSearch 50 | 0.962 | |
| HNSW, efSearch 200 (used) | 0.996 | 0.20 ms |

My first benchmark used whole papers as queries and said efSearch 50 was fine. Then I
searched "gini coefficient" and the three best papers were missing. Real searches are
short, so I changed the benchmark to match.

I also compared the three methods on queries I labelled, with an AI model helping on the
abstracts I wasn't sure about. Recall@5 was 0.73 for vector, 0.74 for keyword and 0.74 for
hybrid. That is only five queries, so it's too early to pick a winner.

## Running it

You need Docker, Python 3.12 and the
[arXiv metadata file](https://www.kaggle.com/datasets/Cornell-University/arxiv) (over 5 GB)
in `data/`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-model.txt

docker compose up -d
docker compose exec -T db psql -U papers -d papers < db/001_schema.sql

python -m papers.ingest data/arxiv-metadata-oai-snapshot.json
python -m papers.embed
uvicorn papers.api:app
```

Ingest keeps one line in 80 by default. Then try a search:

```bash
curl "localhost:8000/search?q=gini+coefficient&k=5"
```

The tests use their own database:

```bash
docker compose exec db createdb -U papers papers_test
python -m pytest
```

## What doesn't work yet

- "how unequally something is spread across a population" should find papers on the Gini
  coefficient. All three methods return epidemics instead.
- The API only uses vector search.

Next up are answers with checked citations, hybrid search in the API, and loading new papers
through Kafka.