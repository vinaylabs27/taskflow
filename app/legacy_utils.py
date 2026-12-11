# legacy helpers - written in 2019, nobody dares touch them. They work, though.
# NOTE: deliberately messy. Used by app/main.py (see docs/LAB_SEEDS.md).
import re

# Display modes for fmt().
MODE_PLAIN = 0
MODE_WITH_PRIORITY = 1
MODE_WITH_TAGS = 2

DEFAULT_MAX_TITLE_LENGTH = 60
TRUNCATION_SUFFIX = "..."

PRIORITY_MARKERS = {
    "high": "[!] ",
    "medium": "[-] ",
}
DEFAULT_PRIORITY_MARKER = "[ ] "  # low, or any priority not listed above

TAG_SEPARATOR = ", "


def _truncate(text, max_length):
    if len(text) > max_length:
        return text[: max_length - len(TRUNCATION_SUFFIX)] + TRUNCATION_SUFFIX
    return text


def fmt(task, mode=MODE_PLAIN, max_length=DEFAULT_MAX_TITLE_LENGTH):
    """Return the task title for display, truncated to max_length.

    MODE_WITH_PRIORITY prefixes a priority marker, MODE_WITH_TAGS appends the
    tags in brackets. Any other mode returns the plain (truncated) title.
    """
    title = _truncate(task.title.strip(), max_length)

    if mode == MODE_WITH_PRIORITY:
        marker = PRIORITY_MARKERS.get(task.priority.value, DEFAULT_PRIORITY_MARKER)
        return marker + title

    if mode == MODE_WITH_TAGS:
        if len(task.tags) > 0:
            return title + " (" + TAG_SEPARATOR.join(task.tags) + ")"
        return title

    return title


TAG_DELIMITERS = re.compile(r"[,;]")
DISALLOWED_TAG_CHARS = re.compile(r"[^a-z0-9_-]")


def _normalise_tag(raw_tag):
    # Lower-case first, so upper-case letters survive the character filter.
    return DISALLOWED_TAG_CHARS.sub("", raw_tag.strip().lower())


def clean_tags(raw_tags):
    """Split a comma- or semicolon-separated string into clean, unique tags.

    Tags are lower-cased and stripped of any character other than a-z, 0-9,
    "_" and "-". Empty tags and duplicates are dropped; first-seen order is
    kept. None gives an empty list.
    """
    tags = []
    if raw_tags is None:
        return tags
    for raw_tag in TAG_DELIMITERS.split(raw_tags):
        tag = _normalise_tag(raw_tag)
        if tag and tag not in tags:
            tags.append(tag)
    return tags


PRIORITY_POINTS = {
    "high": 30,
    "medium": 20,
}
DEFAULT_PRIORITY_POINTS = 10  # low, or any priority not listed above

# Due-date bands, measured in days from today until the due date.
OVERDUE_POINTS = 50  # due date already passed
DUE_TODAY_POINTS = 40
DUE_SOON_DAYS = 3
DUE_SOON_POINTS = 25  # due in 1 to DUE_SOON_DAYS days
DUE_THIS_WEEK_DAYS = 7
DUE_THIS_WEEK_POINTS = 10  # due in DUE_SOON_DAYS + 1 to DUE_THIS_WEEK_DAYS days
# Anything due later, or with no due date, gets no due-date points.

DONE_SCORE = 0


def _priority_points(task):
    return PRIORITY_POINTS.get(task.priority.value, DEFAULT_PRIORITY_POINTS)


def _due_date_points(task, today):
    if task.due_date is None:
        return 0
    days_until_due = (task.due_date - today).days
    if days_until_due < 0:
        return OVERDUE_POINTS
    if days_until_due == 0:
        return DUE_TODAY_POINTS
    if days_until_due <= DUE_SOON_DAYS:
        return DUE_SOON_POINTS
    if days_until_due <= DUE_THIS_WEEK_DAYS:
        return DUE_THIS_WEEK_POINTS
    return 0


def score(task, today):
    """Return how urgent a task is: higher means more urgent. Done tasks score 0."""
    if task.done:
        return DONE_SCORE
    return _priority_points(task) + _due_date_points(task, today)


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
