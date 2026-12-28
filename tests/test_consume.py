from datetime import date

import pytest

from papers.consume import decide, read_message

ROW = ("Gini means", "We study means", date(2026, 5, 10), True)
PAPER = {"title": "Gini means", "abstract": "We study means", "updated": "2026-05-10"}


@pytest.mark.parametrize(
    ("row", "changes", "expected"),
    [
        (None, {}, "new"),
        (ROW, {}, "same"),
        (ROW, {"updated": "2026-03-01"}, "old"),
        (ROW, {"updated": "2026-07-01", "abstract": "New text"}, "new"),
        ((*ROW[:3], False), {}, "new"),
    ],
)
def test_decide(row, changes, expected):
    assert decide(row, PAPER | changes) == expected


@pytest.mark.parametrize("bad", [b"not json", b"5", b"{}", None])
def test_bad_message_is_rejected(bad):
    with pytest.raises((ValueError, TypeError)):
        read_message(bad)
