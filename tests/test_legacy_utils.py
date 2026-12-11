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


def test_fmt_truncates():
    assert fmt(make_task(1, "x" * 80), 0, 10) == "xxxxxxx..."


def test_clean_tags():
    assert clean_tags("Home, work;HOME,  ,a b") == ["home", "work", "ab"]
    assert clean_tags(None) == []


def test_score_and_summary():
    late = make_task(1, priority=Priority.high, due_date=TODAY.replace(day=10))
    done = make_task(2, done=True)
    assert score(late, TODAY) == 80
    assert score(done, TODAY) == 0
    assert summary([late, done], TODAY) == {"total": 2, "done": 1, "open": 1, "urgent": 1}


# Characterisation tests: they pin the current behaviour, whether or not it is ideal.

@pytest.mark.parametrize("mode", [3, -1, 99])
def test_fmt_unknown_mode_returns_plain_title(mode):
    t = make_task(1, "  Ship it  ", priority=Priority.high, tags=["a"])
    assert fmt(t, mode) == "Ship it"


@pytest.mark.parametrize("mode", [3, -1])
def test_fmt_unknown_mode_still_truncates(mode):
    assert fmt(make_task(1, "x" * 80), mode, 10) == "xxxxxxx..."


BASE = {Priority.high: 30, Priority.medium: 20, Priority.low: 10}


@pytest.mark.parametrize("priority", list(Priority))
@pytest.mark.parametrize(
    ("days", "bonus"),
    [
        (0, 40),   # due today
        (1, 25),   # within 3 days
        (3, 25),   # within 3 days, upper edge
        (4, 10),   # within 7 days, lower edge
        (7, 10),   # within 7 days, upper edge
        (8, 0),    # later
        (30, 0),   # later
    ],
)
def test_score_by_due_date_and_priority(priority, days, bonus):
    t = make_task(1, priority=priority, due_date=TODAY + timedelta(days=days))
    assert score(t, TODAY) == BASE[priority] + bonus
