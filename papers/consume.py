import json

from confluent_kafka import Consumer


def main():
    consumer = Consumer(
        {
            "bootstrap.servers": "localhost:9092",
            "broker.address.family": "v4",
            "group.id": "embedder",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )

    consumer.subscribe(["papers"])

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print(msg.error())
                continue
            paper = json.loads(msg.value())
            print(paper["arxiv_id"], ":", paper["title"])
    finally:
        consumer.close()


if __name__ == "main":
    main()
