from papers.score import recall


def test_recall_good_papers():
    assert recall(["A", "B", "X"], {"A", "C", "B"}, k=3) == 2 / 3


def test_recall_ignores_paper():
    assert recall(["A", "X", "B"], {"A", "B", "C"}, k=2) == 1 / 3


def test_recall_one_paper():
    assert recall(["A"], {"A", "B", "C"}, k=5) == 1 / 3
