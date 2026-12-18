from datetime import timedelta

from app import filters
from app.schemas import Priority
from tests.conftest import TODAY, make_task


def test_filter_by_priority(sample_tasks):
    result = filters.filter_by_priority(sample_tasks, Priority.high)
    assert [t.id for t in result] == [1]


def test_filter_by_tag_is_case_insensitive(sample_tasks):
    assert [t.id for t in filters.filter_by_tag(sample_tasks, "DOCS")] == [1, 3]


def test_search_tasks(sample_tasks):
    assert [t.id for t in filters.search_tasks(sample_tasks, "bug")] == [2]


def test_filter_overdue(sample_tasks):
    assert [t.id for t in filters.filter_overdue(sample_tasks, TODAY)] == [2]


def test_sort_by_priority(sample_tasks):
    assert [t.id for t in filters.sort_tasks(sample_tasks, "priority")] == [1, 3, 2]


def test_sort_by_title(sample_tasks):
    assert [t.id for t in filters.sort_tasks(sample_tasks, "title")] == [2, 3, 1]


def test_sort_unknown_key_raises(sample_tasks):
    try:
        filters.sort_tasks(sample_tasks, "colour")
    except ValueError as exc:
        assert "unknown sort key" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_filter_open_drops_done_tasks(sample_tasks):
    sample_tasks[1].done = True
    assert [t.id for t in filters.filter_open(sample_tasks)] == [1, 3]


def test_filter_open_keeps_done_tasks_when_asked(sample_tasks):
    sample_tasks[1].done = True
    assert [t.id for t in filters.filter_open(sample_tasks, include_completed=True)] == [1, 2, 3]


def test_filter_due_soon_includes_task_due_today() -> None:
    tasks = [make_task(1, due_date=TODAY)]
    assert [t.id for t in filters.filter_due_soon(tasks, days=3, today=TODAY)] == [1]


def test_filter_due_soon_includes_task_due_on_last_day() -> None:
    tasks = [make_task(1, due_date=TODAY + timedelta(days=3))]
    assert [t.id for t in filters.filter_due_soon(tasks, days=3, today=TODAY)] == [1]


def test_filter_due_soon_excludes_done_tasks() -> None:
    tasks = [make_task(1, due_date=TODAY + timedelta(days=1), done=True)]
    assert filters.filter_due_soon(tasks, days=3, today=TODAY) == []


def test_filter_due_soon_excludes_tasks_without_due_date() -> None:
    tasks = [make_task(1)]
    assert filters.filter_due_soon(tasks, days=3, today=TODAY) == []


def test_filter_due_soon_excludes_overdue_tasks() -> None:
    tasks = [make_task(1, due_date=TODAY - timedelta(days=1))]
    assert filters.filter_due_soon(tasks, days=3, today=TODAY) == []


def test_filter_due_soon_excludes_tasks_beyond_window() -> None:
    tasks = [make_task(1, due_date=TODAY + timedelta(days=4))]
    assert filters.filter_due_soon(tasks, days=3, today=TODAY) == []


def test_filter_due_soon_sorts_earliest_first() -> None:
    tasks = [
        make_task(1, due_date=TODAY + timedelta(days=2)),
        make_task(2, due_date=TODAY),
        make_task(3, due_date=TODAY + timedelta(days=1)),
    ]
    assert [t.id for t in filters.filter_due_soon(tasks, days=3, today=TODAY)] == [2, 3, 1]


def test_filter_due_soon_breaks_same_day_ties_by_id() -> None:
    tasks = [
        make_task(2, due_date=TODAY + timedelta(days=1)),
        make_task(1, due_date=TODAY + timedelta(days=1)),
    ]
    assert [t.id for t in filters.filter_due_soon(tasks, days=3, today=TODAY)] == [1, 2]
