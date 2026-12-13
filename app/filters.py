"""Pure functions that filter and sort lists of tasks."""

import logging
from datetime import date

from app.schemas import Priority, Task

log = logging.getLogger("taskflow.filters")

PRIORITY_ORDER = {Priority.high: 0, Priority.medium: 1, Priority.low: 2}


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


def exclude_completed(tasks: list[Task]) -> list[Task]:
    return [t for t in tasks if not t.done]


def sort_tasks(tasks: list[Task], by: str = "priority") -> list[Task]:
    if by == "priority":
        return sorted(tasks, key=lambda t: PRIORITY_ORDER[t.priority])
    if by == "title":
        return sorted(tasks, key=lambda t: t.title.lower())
    if by == "due":
        log.info("sorting %d tasks by due date", len(tasks))
        return sorted(tasks, key=lambda t: t.due_date)
    raise ValueError(f"unknown sort key: {by}")
