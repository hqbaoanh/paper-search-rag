import pytest
from fastapi.testclient import TestClient

from papers.api import app

client = TestClient(app)


@pytest.fixture
def fake_search():
    app.state.search = lambda q, k: [{"arxiv_id": "1", "title": q, "score": 0.9}] * k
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
