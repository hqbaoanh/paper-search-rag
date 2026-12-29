import json

import psycopg
from confluent_kafka import Consumer, Producer

from papers.ingest import DATABASE_URL, KAFKA_SERVERS, upsert


def read_message(value):
    paper = json.loads(value)
    if not isinstance(paper, dict):
        raise TypeError("not a paper")

    for field in ("arxiv_id", "title", "abstract"):
        if not paper.get(field):
            raise ValueError(f"missing {field}")

    for field in ("authors", "categories", "primary_category", "updated"):
        if field not in paper:
            raise ValueError(f"missing {field}")
    return paper


def save(conn, paper, vector):
    upsert(conn, [paper])
    conn.execute(
        "UPDATE papers SET vector=%s, embedded_at = now() where arxiv_id =%s",
        (vector, paper["arxiv_id"]),
    )
    conn.commit()


def current(conn, arxiv_id):
    row = conn.execute(
        "SELECT title, abstract, updated, vector IS NOT NULL FROM papers WHERE arxiv_id = %s",
        (arxiv_id,),
    ).fetchone()
    conn.commit()
    return row


def decide(row, paper):
    if row is None:
        return "new"
    title, abstract, updated, has_vector = row
    if updated and paper["updated"] and str(updated) > paper["updated"]:
        return "old"
    if (
        title
        and abstract
        and paper["title"] == title
        and paper["abstract"] == abstract
        and has_vector
    ):
        return "same"
    return "new"


def main():
    from sentence_transformers import SentenceTransformer

    from papers.embed import MODEL

    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA_SERVERS,
            "broker.address.family": "v4",
            "group.id": "embedder",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    dead = Producer({"bootstrap.servers": KAFKA_SERVERS, "acks": "all"})
    consumer.subscribe(["papers"])

    model = SentenceTransformer(MODEL)

    with psycopg.connect(DATABASE_URL) as conn:
        try:
            while True:
                msg = consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    print(msg.error())
                    continue
                try:
                    paper = read_message(msg.value())
                except (TypeError, ValueError) as e:
                    print("dead:", msg.key(), e)
                    dead.produce("papers.dead", key=msg.key(), value=msg.value())
                    dead.flush()
                    consumer.commit(message=msg, asynchronous=False)
                    continue

                row = current(conn, paper["arxiv_id"])
                status = decide(row, paper)
                print(status, paper["arxiv_id"])
                if status == "old":
                    consumer.commit(message=msg, asynchronous=False)
                    continue

                if status == "same":
                    upsert(conn, [paper])
                    conn.commit()
                    consumer.commit(message=msg, asynchronous=False)
                    continue

                text = f"{paper['title']}.{paper['abstract']}"
                vector = model.encode(
                    text, normalize_embeddings=True, show_progress_bar=False
                ).tolist()
                save(conn, paper, vector)

                consumer.commit(message=msg, asynchronous=False)

        finally:
            consumer.close()


if __name__ == "__main__":
    main()
