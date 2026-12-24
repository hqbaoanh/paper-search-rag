import json
from pathlib import Path

from papers.hybrid import load, search


def recall(found, good, k):
    count = 0
    for item in found[:k]:
        if item in good:
            count += 1

    return count / len(good)


def main():
    path = Path("eval/labels.json")
    labels = json.loads(path.read_text()) if path.exists() else {}
    model, keyword, vectors, papers = load()
    score = {"vector": [], "keyword": [], "hybrid": []}
    for query, marks in labels.items():
        good = {id for id, mark in marks.items() if mark}
        if not good:
            continue

        by_vector, by_keyword, hybrid = search(model, query, keyword, vectors)
        results = {"vector": by_vector, "keyword": by_keyword, "hybrid": hybrid}
        for name, found in results.items():
            ids = [papers[i][0] for i in found]
            rc = recall(ids, good, 5)
            score[name].append(rc)
            print(query, name, rc)

    for name, values in score.items():
        average = sum(values) / len(values)
        print(f"{name}: {average:.2f}")


if __name__ == "__main__":
    main()
