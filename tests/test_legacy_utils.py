from datetime import timedelta

import pytest

from app.legacy_utils import clean_tags, fmt, score, summary
from app.schemas import Priority
from tests.conftest import TODAY, make_task


def test_fmt_modes():
    t = make_task(1, "  Ship it  ", priority=Priority.high, tags=["a", "b"])
    assert fmt(t) == "Ship it"
    assert fmt(t, 1) == "[!] Ship it"
    assert fmt(t, 2) == "Ship it (a, b)"


@pytest.mark.parametrize("mode", [3, -1, 99])
def test_fmt_unknown_mode_falls_back_to_plain(mode):
    # Characterisation: any mode other than 0, 1 or 2 returns the plain,
    # stripped (and truncated) title, with no marker and no tags.
    t = make_task(1, "  Ship it  ", priority=Priority.high, tags=["a", "b"])
    assert fmt(t, mode) == "Ship it"
    assert fmt(make_task(2, "x" * 80), mode, 10) == "xxxxxxx..."


def test_fmt_truncates():
    assert fmt(make_task(1, "x" * 80), 0, 10) == "xxxxxxx..."


def test_fmt_accepts_legacy_l_keyword():
    assert fmt(make_task(1, "x" * 80), 0, l=10) == "xxxxxxx..."


@pytest.mark.parametrize(
    ("priority", "marker"),
    [(Priority.high, "[!] "), (Priority.medium, "[-] "), (Priority.low, "[ ] ")],
)
def test_fmt_priority_markers(priority, marker):
    assert fmt(make_task(1, "Ship it", priority=priority), 1) == marker + "Ship it"


def test_fmt_tags_mode_without_tags():
    assert fmt(make_task(1, "Ship it", tags=[]), 2) == "Ship it"


def test_clean_tags():
    assert clean_tags("Home, work;HOME,  ,a b") == ["home", "work", "ab"]
    assert clean_tags(None) == []


def test_score_and_summary():
    late = make_task(1, priority=Priority.high, due_date=TODAY.replace(day=10))
    done = make_task(2, done=True)
    assert score(late, TODAY) == 80
    assert score(done, TODAY) == 0
    assert summary([late, done], TODAY) == {"total": 2, "done": 1, "open": 1, "urgent": 1}


# Characterisation: base by priority (high 30, medium 20, low 10) plus a
# due-date bonus (overdue +50, today +40, 1-3 days +25, 4-7 days +10, 8+ days +0).
# Each band is checked at both of its edges.
@pytest.mark.parametrize(
    ("days", "high", "medium", "low"),
    [
        pytest.param(-1, 80, 70, 60, id="overdue-edge"),
        pytest.param(0, 70, 60, 50, id="due-today"),
        pytest.param(1, 55, 45, 35, id="within-3-days-low-edge"),
        pytest.param(3, 55, 45, 35, id="within-3-days-high-edge"),
        pytest.param(4, 40, 30, 20, id="within-7-days-low-edge"),
        pytest.param(7, 40, 30, 20, id="within-7-days-high-edge"),
        pytest.param(8, 30, 20, 10, id="later-low-edge"),
        pytest.param(30, 30, 20, 10, id="later-far"),
    ],
)
def test_score_by_due_date_and_priority(days, high, medium, low):
    due = TODAY + timedelta(days=days)
    expected = {Priority.high: high, Priority.medium: medium, Priority.low: low}
    for priority, want in expected.items():
        t = make_task(1, priority=priority, due_date=due)
        assert score(t, TODAY) == want, priority
