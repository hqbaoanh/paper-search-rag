<h1 align="center">Paper Search RAG</h1>

<p align="center">
  Ask a question in plain English and get a short answer that cites the arXiv papers it came from.
</p>

<p align="center">
  <a href="https://dbw645h0pvfls.cloudfront.net"><b>Try it live</b></a> ·
  <a href="#results">Results</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#running-it">Run it yourself</a> ·
  <a href="https://github.com/hqbaoanh/paper-search-rag/actions/workflows/ci.yml">Tests</a>
</p>

<p>
  <a href="https://dbw645h0pvfls.cloudfront.net">
    <img src="docs/screenshot.png" alt="A question, a short answer with citations, and the papers it cites" width="100%">
  </a>
</p>

https://github.com/user-attachments/assets/564ed5ff-6da8-479b-afa5-ce254da2334e

The example questions always work. Live search may be paused between demos to save cost.

It searches more than 21,000 papers in math, statistics and machine learning. If an answer
cites a paper that the search didn't find, the answer is hidden and only the papers are shown.

I got the idea from a research job where I spent a summer pulling publication records.
Keyword search kept missing papers I knew were related, because the same idea shows up
under different names.

**Live on AWS:** Python, FastAPI, FAISS, PostgreSQL (RDS), React, TypeScript, Docker,
Terraform and GitHub Actions.

**Runs locally in Docker Compose:** Kafka for new papers and Redis for repeated questions.

## Results

| What I measured | Result |
| --- | --- |
| Share of the true top 10 papers found (recall@10), on 500 short queries | 96.2% to 99.6% |
| FAISS lookup, not counting the time to embed the question | 0.20 ms, against 0.31 ms for exact search |
| Kafka crash test, consumer killed with 1,013 papers still waiting | All 1,436 papers saved, none lost or duplicated |
| Same question again, served from Redis without calling Claude | 4.6 s to 5 ms |
| Docker image size | 10.5 GB to 2.2 GB |
| From `git push` to live on AWS | Under 8 minutes |

The search numbers come from an earlier index of 14,513 papers. The Kafka and Redis numbers
were measured on my laptop.

## How it works

```mermaid
flowchart LR
    user([You]) --> cf[CloudFront]
    cf --> page[React page on S3]
    cf -- /ask --> lb[Load balancer]
    lb --> api[FastAPI on ECS Fargate]
    api --> db[(PostgreSQL on RDS)]
    api --> llm[Claude]
```

1. The API turns the question into a vector and finds the five closest papers in a FAISS index.
2. Claude writes an answer using only those five abstracts.
3. The API checks that every cited paper is one of the five before it shows the answer.

| Part | What it uses |
| --- | --- |
| Embeddings | `all-MiniLM-L6-v2`, 384 dimensions, on the title and abstract |
| Index | FAISS HNSW, M 32, efConstruction 200, efSearch 200 |
| Answers | Claude Haiku 5.5 (`claude-haiku-5-5`) |

New papers come in through Kafka. A consumer creates the vector and saves the paper to
PostgreSQL. The API checks for new papers every 30 seconds and rebuilds its index in the
background, so it doesn't need a restart.

## Choices I made

**Testing search with short queries.** My first benchmark used whole papers as queries and
said the faster setting was fine. Then I searched "gini coefficient" and the three best
papers were missing. Real searches are short, so I changed the benchmark and tuned the index
again.

**HNSW, even though exact search is fast enough.** With this many papers the two are 0.11 ms
apart, so HNSW isn't needed yet. Exact search slows down in step with the number of papers,
and arXiv has over 3 million, so I wanted to learn what recall I'd give up and how to
measure it.

**Kafka, even though a script would do.** A batch of 1,400 papers doesn't need a message
broker. I used one to learn what happens when a consumer dies halfway, and tested it by
killing one.

**Saving before moving the Kafka offset.** If the consumer crashes in between, it reads the
same paper twice. Saving a paper twice changes nothing, but skipping one would lose it.

**No AWS keys in GitHub.** GitHub Actions gets a short-lived role through OIDC. It can push
an image, restart the API and update the page, and nothing else.

**One way in.** The load balancer only accepts traffic from CloudFront, so people can't go
around it and call the API directly.

**Fargate, not Kubernetes.** It's one small service, so a cluster would be more work to run
than the app itself.

## Running it

You need Docker, Python 3.12, Node 22 and the
[arXiv metadata file](https://www.kaggle.com/datasets/Cornell-University/arxiv) (over 5 GB)
in `data/`.

Or skip the download and use the 200 papers in `sample/papers.jsonl`, with
`python -m papers.ingest sample/papers.jsonl --every 1` in place of the ingest line below.

Load the papers:

```bash
mkdir -p data
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-model.txt

docker compose up -d db redis
cat db/*.sql | docker compose exec -T db psql -U papers -d papers

python -m papers.ingest data/arxiv-metadata-oai-snapshot.json
python -m papers.embed
python -m papers.backfill
```

Ingest keeps one line in 80 by default. `embed` writes the vectors to a file and `backfill`
copies them into PostgreSQL. Start the API:

```bash
export ANTHROPIC_API_KEY=your-key
uvicorn papers.api:app --port 8001
```

Without a key you still get the papers, just no written answer. In a second terminal, start
the page and open http://localhost:5173:

```bash
cd web
npm ci
npm run dev
```

To send new papers through Kafka:

```bash
docker compose up -d --build kafka consumer
python -m papers.produce data/arxiv-metadata-oai-snapshot.json
```

The tests use their own database:

```bash
docker compose exec db createdb -U papers papers_test
python -m pytest
cd web && npm test
```

## What doesn't work yet

- "how unequally something is spread across a population" should find papers on the Gini
  coefficient, but it returns epidemics. Keyword search gets it wrong too. My guess is that
  "spread" and "population" pull both towards disease, and nothing in the question says
  income or inequality. I'd try a model trained on scientific text next.
- The site only uses vector search. Hybrid search with BM25 works from the command line, but
  I haven't labelled enough queries to know if it's better.
- The citation check proves that a paper was found, not that the sentence about it is right.

## Next

- Redis on AWS, so a repeated question doesn't pay for Claude twice.
- A limit on questions per person, so nobody can run up the bill.
