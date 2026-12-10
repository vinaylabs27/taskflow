from datetime import date

from app.models import Task


def filter_overdue(tasks: list[Task], today: date | None = None) -> list[Task]:
    today = today or date.today()
    return [t for t in tasks if t.due_date is not None and t.due_date < today]


def filter_by_tag(tasks: list[Task], tag: str) -> list[Task]:
    return [t for t in tasks if tag in t.tags]


def sort_tasks(tasks: list[Task], by: str = "id") -> list[Task]:
    if by == "due":
        return sorted(tasks, key=lambda t: t.due_date)
    if by == "title":
        return sorted(tasks, key=lambda t: t.title.lower())
    return sorted(tasks, key=lambda t: t.id)
