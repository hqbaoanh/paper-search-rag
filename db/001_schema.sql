-- One row per arXiv paper. arxiv_id is the natural key, so reloading a snapshot
-- updates rows in place instead of duplicating them.
CREATE TABLE IF NOT EXISTS papers (
    arxiv_id         TEXT PRIMARY KEY,
    title            TEXT NOT NULL,
    abstract         TEXT NOT NULL,
    authors          TEXT NOT NULL,
    categories       TEXT[] NOT NULL,
    primary_category TEXT NOT NULL,
    updated          DATE
);

CREATE INDEX IF NOT EXISTS papers_primary_category ON papers (primary_category);
