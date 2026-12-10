from datetime import date, timedelta

from app.filters import filter_by_tag, filter_overdue, sort_tasks
from app.models import Task

TODAY = date(2026, 12, 10)


def make(id, title="t", done=False, days=None, tags=None):
    due = TODAY + timedelta(days=days) if days is not None else None
    return Task(id=id, title=title, done=done, due_date=due, tags=tags or [])


def test_overdue_returns_past_due_open_task():
    tasks = [make(1, days=-2), make(2, days=3)]
    assert [t.id for t in filter_overdue(tasks, TODAY)] == [1]


def test_overdue_ignores_tasks_without_due_date():
    assert filter_overdue([make(1)], TODAY) == []


def test_filter_by_tag():
    tasks = [make(1, tags=["bug"]), make(2, tags=["docs"])]
    assert [t.id for t in filter_by_tag(tasks, "bug")] == [1]


def test_sort_by_title_is_case_insensitive():
    tasks = [make(1, title="beta"), make(2, title="Alpha")]
    assert [t.id for t in sort_tasks(tasks, by="title")] == [2, 1]


def test_sort_by_id_is_default():
    tasks = [make(3), make(1), make(2)]
    assert [t.id for t in sort_tasks(tasks)] == [1, 2, 3]
