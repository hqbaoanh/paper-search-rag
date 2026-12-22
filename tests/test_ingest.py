import json
import os
from pathlib import Path

import psycopg
import pytest

from papers.ingest import batches, clean, parse_line, read_papers, upsert

TEST_DB = os.getenv("TEST_DATABASE_URL", "postgresql://papers:papers@localhost:5432/papers_test")
SCHEMA = Path(__file__).parent.parent / "db" / "001_schema.sql"


def line(**changes) -> str:
    paper = {
        "id": "2101.00001",
        "title": "On the Gini\n  coefficient",
        "abstract": "  We study\ninequality. ",
        "authors": "A. Author and B. Author",
        "categories": "math.PR stat.ML",
        "update_date": "2021-01-05",
    }
    paper.update(changes)
    return json.dumps(paper)


def test_clean_collapses_whitespace():
    assert clean("  a\n  b\t c ") == "a b c"


def test_parse_good_line():
    row = parse_line(line())
    assert row["arxiv_id"] == "2101.00001"
    assert row["title"] == "On the Gini coefficient"
    assert row["abstract"] == "We study inequality."
    assert row["categories"] == ["math.PR", "stat.ML"]
    assert row["primary_category"] == "math.PR"
    assert str(row["updated"]) == "2021-01-05"


def test_wanted_category_can_come_second():
    assert parse_line(line(categories="cs.CV cs.LG")) is not None


def test_unwanted_category_is_skipped():
    assert parse_line(line(categories="astro-ph.GA")) is None


@pytest.mark.parametrize("bad", ["not json", line(title=""), line(abstract="  \n"), line(id=None)])
def test_broken_lines_raise(bad):
    with pytest.raises(ValueError):
        parse_line(bad)


def test_one_broken_line_does_not_stop_the_load():
    stats = {"kept": 0, "skipped": 0, "rejected": 0}
    lines = [line(), "not json", line(categories="astro-ph.GA"), line(id="2101.00002")]
    rows = list(read_papers(lines, stats))
    assert [r["arxiv_id"] for r in rows] == ["2101.00001", "2101.00002"]
    assert stats == {"kept": 2, "skipped": 1, "rejected": 1}


def test_read_papers_is_lazy():
    def endless():
        while True:
            yield line()

    stats = {"kept": 0, "skipped": 0, "rejected": 0}
    assert next(read_papers(endless(), stats))["arxiv_id"] == "2101.00001"


def test_batches_keeps_the_short_last_one():
    assert [len(b) for b in batches(({"n": i} for i in range(5)), 2)] == [2, 2, 1]


@pytest.fixture
def conn():
    with psycopg.connect(TEST_DB) as c:
        c.execute("DROP TABLE IF EXISTS papers")
        c.execute(SCHEMA.read_text())
        c.commit()
        yield c


def count(conn) -> int:
    return conn.execute("SELECT count(*) FROM papers").fetchone()[0]


def test_loading_twice_changes_nothing(conn):
    rows = [parse_line(line(id=f"2101.{i:05d}")) for i in range(50)]
    upsert(conn, rows)
    before = conn.execute("SELECT * FROM papers ORDER BY arxiv_id").fetchall()
    upsert(conn, rows)
    after = conn.execute("SELECT * FROM papers ORDER BY arxiv_id").fetchall()
    assert len(before) == 50
    assert after == before


def test_reload_updates_the_row(conn):
    upsert(conn, [parse_line(line())])
    upsert(conn, [parse_line(line(title="New title"))])
    assert count(conn) == 1
    assert conn.execute("SELECT title FROM papers").fetchone()[0] == "New title"


def test_upsert_commits(conn):
    upsert(conn, [parse_line(line())])
    with psycopg.connect(TEST_DB) as other:
        assert count(other) == 1
