import json
import random
from pathlib import Path

from papers.hybrid import load, search


def make_pool(lists, k):

    ret = set()
    for found in lists:
        ret.update(found[:k])

    ret = list(ret)
    random.shuffle(ret)

    return ret


def ask(title):
    print(title)
    answer = input("y or n? ")
    while answer not in ("y", "n"):
        answer = input("y or n? ")

    return answer == "y"


def main():
    path = Path("eval/labels.json")
    labels = json.loads(path.read_text()) if path.exists() else {}

    model, keyword, vectors, papers = load()

    for query in Path("eval/queries.txt").read_text().splitlines():
        by_vector, by_keyword, hybrid = search(model, query, keyword, vectors)
        lists = [by_vector, by_keyword, hybrid]
        pool = make_pool(lists, 5)

        marks = labels.setdefault(query, {})
        for i in pool:
            arxiv_id, title, abstract = papers[i]
            if arxiv_id in marks:
                continue
            print("\nQuery: ", query)
            print(abstract[:300])
            marks[arxiv_id] = ask(title)
            path.write_text(json.dumps(labels, indent=2))


if __name__ == "__main__":
    main()
