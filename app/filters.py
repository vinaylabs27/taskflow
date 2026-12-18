"""Pure functions that filter and sort lists of tasks."""

import logging
from datetime import date, timedelta

from app.schemas import Priority, Task

log = logging.getLogger("taskflow.filters")

PRIORITY_ORDER = {Priority.high: 0, Priority.medium: 1, Priority.low: 2}


def filter_open(tasks: list[Task], include_completed: bool = False) -> list[Task]:
    """Drop the tasks that are done, unless they are asked for too."""
    if include_completed:
        return tasks
    return [t for t in tasks if not t.done]


def filter_by_priority(tasks: list[Task], priority: Priority) -> list[Task]:
    return [t for t in tasks if t.priority == priority]


def filter_by_tag(tasks: list[Task], tag: str) -> list[Task]:
    wanted = tag.strip().lower()
    return [t for t in tasks if wanted in (x.lower() for x in t.tags)]


def search_tasks(tasks: list[Task], text: str) -> list[Task]:
    needle = text.strip().lower()
    return [t for t in tasks if needle in t.title.lower()]


def filter_overdue(tasks: list[Task], today: date | None = None) -> list[Task]:
    today = today or date.today()
    return [t for t in tasks if t.due_date is not None and t.due_date < today]


def filter_due_soon(tasks: list[Task], days: int = 3, today: date | None = None) -> list[Task]:
    """Return open tasks due from today to today + days, earliest due date first."""
    if days < 0:
        raise ValueError(f"days must not be negative: {days}")
    today = today or date.today()
    end = today + timedelta(days=days)
    due = [t for t in tasks if not t.done and t.due_date is not None and today <= t.due_date <= end]
    return sorted(due, key=lambda t: (t.due_date, t.id))


def sort_tasks(tasks: list[Task], by: str = "priority") -> list[Task]:
    if by == "priority":
        return sorted(tasks, key=lambda t: PRIORITY_ORDER[t.priority])
    if by == "title":
        return sorted(tasks, key=lambda t: t.title.lower())
    if by == "due":
        log.info("sorting %d tasks by due date", len(tasks))
        return sorted(tasks, key=lambda t: t.due_date)
    raise ValueError(f"unknown sort key: {by}")
