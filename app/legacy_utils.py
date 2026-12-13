# Legacy helpers from 2019, used by app/main.py (see docs/LAB_SEEDS.md).
# Behaviour is pinned by tests/test_legacy_utils.py.
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas import Task


def fmt(
    task: "Task",
    mode: int = 0,
    max_length: int = 60,
    *,
    l: int | None = None,  # noqa: E741 - deprecated alias for max_length
) -> str:
    """Format a task title: mode 0 plain, 1 with priority marker, 2 with tags."""
    if l is not None:
        max_length = l
    title = task.title.strip()
    if len(title) > max_length:
        title = title[:max_length - 3] + "..."

    if mode == 1:
        if task.priority.value == "high":
            return "[!] " + title
        if task.priority.value == "medium":
            return "[-] " + title
        return "[ ] " + title

    if mode == 2:
        if len(task.tags) == 0:
            return title
        return title + " (" + ", ".join(task.tags) + ")"

    return title


def clean_tags(raw_tags: str | None) -> list[str]:
    """Split a comma/semicolon list into lowercase, de-duplicated tags in first-seen order."""
    tags: list[str] = []
    if raw_tags is None:
        return tags
    for part in re.split(r"[,;]", raw_tags):
        tag = re.sub(r"[^a-z0-9_-]", "", part.strip().lower())
        if tag and tag not in tags:
            tags.append(tag)
    return tags


PRIORITY_POINTS = {"high": 30, "medium": 20}
DEFAULT_PRIORITY_POINTS = 10

OVERDUE_POINTS = 50
DUE_TODAY_POINTS = 40
DUE_SOON_DAYS = 3
DUE_SOON_POINTS = 25
DUE_THIS_WEEK_DAYS = 7
DUE_THIS_WEEK_POINTS = 10


def score(t, today):
    """Urgency score for a task: higher = more urgent; done tasks score 0."""
    if t.done:
        return 0

    n = PRIORITY_POINTS.get(t.priority.value, DEFAULT_PRIORITY_POINTS)

    if t.due_date is not None:
        days_left = (t.due_date - today).days
        if days_left < 0:
            n += OVERDUE_POINTS
        elif days_left == 0:
            n += DUE_TODAY_POINTS
        elif days_left <= DUE_SOON_DAYS:
            n += DUE_SOON_POINTS
        elif days_left <= DUE_THIS_WEEK_DAYS:
            n += DUE_THIS_WEEK_POINTS
    return n


def summary(tasks, today):
    r = {"total": 0, "done": 0, "open": 0, "urgent": 0}
    for t in tasks:
        r["total"] += 1
        if t.done:
            r["done"] += 1
        else:
            r["open"] += 1
            if score(t, today) >= 60:
                r["urgent"] += 1
    return r
