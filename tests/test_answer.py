from papers.answer import fake_citations

PAPERS = [("1", "Gini means", "We study means"), ("2", "Income", "We measure inequality")]


def test_none_fake():
    assert fake_citations("Gini measures inequality [2].", PAPERS) == set()


def test_found_fake():
    assert fake_citations("From 1912 [7]", PAPERS) == {"7"}


def test_none_fake_combined_answer():
    assert fake_citations("Both agree [1, 2]", PAPERS) == set()


def test_no_revelant_info():
    assert fake_citations("Cannot find relevant information", PAPERS) == set()
