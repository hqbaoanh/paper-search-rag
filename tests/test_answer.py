import anthropic

from papers import answer
from papers.answer import answer_question, fake_citations

PAPERS = [("1", "Gini means", "We study means"), ("2", "Income", "We measure inequality")]


def test_none_fake():
    assert fake_citations("Gini measures inequality [2].", PAPERS) == set()


def test_found_fake():
    assert fake_citations("From 1912 [7]", PAPERS) == {"7"}


def test_none_fake_combined_answer():
    assert fake_citations("Both agree [1, 2]", PAPERS) == set()


def test_no_revelant_info():
    assert fake_citations("Cannot find relevant information", PAPERS) == set()


def reply(monkeypatch, text):
    monkeypatch.setattr(answer, "ask", lambda prompt: text)
    return answer_question("what is gini?", PAPERS)


def test_good_answer_is_shown(monkeypatch):
    text = "Gini measures inequality [2]."
    assert reply(monkeypatch, text) == {"answer": text, "reason": None}


def test_refusal_is_hidden(monkeypatch):
    result = reply(monkeypatch, "Cannot find relevant information. See [1977-style title].")
    assert result == {"answer": None, "reason": "no evidence"}


def test_answer_without_citation_is_hidden(monkeypatch):
    result = reply(monkeypatch, "Gini measures inequality.")
    assert result == {"answer": None, "reason": "no citation"}


def test_answer_with_fake_citation_is_hidden(monkeypatch):
    result = reply(monkeypatch, "From 1912 [7].")
    assert result == {"answer": None, "reason": "bad citation"}


def test_llm_down(monkeypatch):
    def broken(prompt):
        raise anthropic.AnthropicError("down")

    monkeypatch.setattr(answer, "ask", broken)
    result = answer_question("what is gini?", PAPERS)
    assert result == {"answer": None, "reason": "llm unavailable"}


def test_missing_login_counts_as_llm_unavailable(monkeypatch):
    def no_login(prompt):
        raise TypeError("Could not resolve authentication method")

    monkeypatch.setattr("papers.answer.ask", no_login)
    result = answer_question("gini", [("2101.00001", "title", "abstract")])
    assert result == {"answer": None, "reason": "llm unavailable"}
