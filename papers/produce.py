import argparse
import itertools
import json

from confluent_kafka import Producer

from papers.ingest import KAFKA_SERVERS, read_papers

failed = 0


def report(err, msg):
    global failed
    if err:
        failed += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--start", type=int, default=40)
    ap.add_argument("--every", type=int, default=800)
    args = ap.parse_args()

    producer = Producer({"bootstrap.servers": KAFKA_SERVERS, "acks": "all"})
    stats = {"kept": 0, "skipped": 0, "rejected": 0}
    with open(args.path, encoding="utf-8") as f:
        lines = itertools.islice(f, args.start, None, args.every)
        for paper in read_papers(lines, stats):
            producer.produce(
                "papers", key=paper["arxiv_id"], value=json.dumps(paper), on_delivery=report
            )
            producer.poll(0)
    producer.flush()
    print(stats, "failed:", failed)


if __name__ == "__main__":
    main()
