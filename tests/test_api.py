import anthropic
import pytest
from fastapi.testclient import TestClient

from papers import answer
from papers.api import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def no_cache(monkeypatch):
    monkeypatch.setattr("papers.cache.get", lambda key: None)
    monkeypatch.setattr("papers.cache.put", lambda key, value: None)


@pytest.fixture
def fake_search():
    paper = {"arxiv_id": "1", "title": "Gini", "abstract": "Inequality", "score": 0.9}
    app.state.search = lambda q, k: [paper] * k
    yield
    app.state.search = None


def test_alive_but_not_ready_while_loading():
    assert client.get("/healthz").status_code == 200
    assert client.get("/readyz").status_code == 503


def test_search_returns_k_results(fake_search):
    r = client.get("/search?q=gini&k=3")
    assert len(r.json()["results"]) == 3


@pytest.mark.parametrize("bad", ["q=", "q=gini&k=0", "q=gini&k=999", "k=5"])
def test_bad_input_is_rejected(fake_search, bad):
    assert client.get(f"/search?{bad}").status_code == 422


def test_ask_returns_answer_and_papers(fake_search, monkeypatch):
    monkeypatch.setattr(answer, "ask", lambda prompt: "Gini measures inequality [1].")
    body = client.get("/ask?q=gini").json()
    assert body["answer"] == "Gini measures inequality [1]."
    assert body["reason"] is None
    assert len(body["papers"]) == 5


def test_ask_still_returns_papers_when_llm_is_down(fake_search, monkeypatch):
    def broken(prompt):
        raise anthropic.AnthropicError("down")

    monkeypatch.setattr(answer, "ask", broken)
    r = client.get("/ask?q=gini")
    assert r.status_code == 200
    assert r.json()["answer"] is None
    assert r.json()["reason"] == "llm unavailable"
    assert len(r.json()["papers"]) == 5
