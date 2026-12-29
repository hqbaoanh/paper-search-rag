import argparse
import itertools
import json
import os

import psycopg

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://papers:papers@localhost:5432/papers")
KAFKA_SERVERS = os.getenv("KAFKA_SERVERS", "localhost:9092")
WANTED = ("math.", "stat.", "cs.LG")


def clean(text):
    return " ".join(text.split())


def parse_line(line):
    paper = json.loads(line)

    arxiv_id = clean(paper.get("id") or "")
    title = clean(paper.get("title") or "")
    abstract = clean(paper.get("abstract") or "")
    authors = clean(paper.get("authors") or "")
    categories = clean(paper.get("categories") or "").split()

    if not (arxiv_id and title and abstract and categories):
        raise ValueError("missing field")

    if not any(c.startswith(WANTED) for c in categories):
        return None

    return {
        "arxiv_id": arxiv_id,
        "title": title,
        "abstract": abstract,
        "authors": authors,
        "categories": categories,
        "primary_category": categories[0],
        "updated": paper.get("update_date"),
    }


def read_papers(lines, stats):
    for line in lines:
        try:
            row = parse_line(line)
        except ValueError:
            stats["rejected"] += 1
            continue
        if row is None:
            stats["skipped"] += 1
            continue
        stats["kept"] += 1
        yield row


def batches(rows, size):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def upsert(conn, rows):
    sql = """
        INSERT INTO papers (arxiv_id, title, abstract, authors,
                            categories, primary_category, updated)
        VALUES (%(arxiv_id)s, %(title)s, %(abstract)s, %(authors)s, %(categories)s, %(primary_category)s, %(updated)s)
        ON CONFLICT (arxiv_id) DO UPDATE SET
            title = EXCLUDED.title,
            abstract = EXCLUDED.abstract,
            authors = EXCLUDED.authors,
            categories = EXCLUDED.categories,
            primary_category = EXCLUDED.primary_category,
            updated = EXCLUDED.updated
    """
    with conn.cursor() as cur:
        cur.executemany(sql, rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--every", type=int, default=80)
    ap.add_argument("--batch-size", type=int, default=1000)
    args = ap.parse_args()

    stats = {"kept": 0, "skipped": 0, "rejected": 0}
    with open(args.path, encoding="utf-8") as f, psycopg.connect(DATABASE_URL) as conn:
        # file is sorted by id, so the first N lines would all be old papers
        lines = itertools.islice(f, 0, None, args.every)
        for batch in batches(read_papers(lines, stats), args.batch_size):
            upsert(conn, batch)
            conn.commit()
        total = conn.execute("SELECT count(*) FROM papers").fetchone()[0]
    print(stats, "rows:", total)


if __name__ == "__main__":
    main()
