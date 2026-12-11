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
