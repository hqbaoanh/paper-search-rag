from papers.hybrid import build_keyword, keyword_search, rrf


def test_rrf_rewards_agreement_and_rank():
    assert rrf([["A", "B", "C"], ["C", "A", "D"]], 4) == ["A", "C", "B", "D"]


def test_keyword_drops_papers_that_do_not_match():
    index = build_keyword(["Gini means", "Ginibre matrices", "binomial identity"])
    assert keyword_search(index, "gini", 3) == [0]
