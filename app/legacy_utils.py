# legacy helpers - written in 2019, nobody dares touch them. They work, though.
# NOTE: deliberately messy. Used by app/main.py (see docs/LAB_SEEDS.md).
import re


def fmt(t, mode=0, l=60):
    # mode 0 = plain, 1 = with priority marker, 2 = with tags
    s = t.title.strip()
    if len(s) > l:
        s = s[:l - 3] + "..."
    if mode == 0:
        return s
    elif mode == 1:
        if t.priority.value == "high":
            return "[!] " + s
        elif t.priority.value == "medium":
            return "[-] " + s
        else:
            return "[ ] " + s
    elif mode == 2:
        x = s
        if len(t.tags) > 0:
            x = x + " (" + ", ".join(t.tags) + ")"
        return x
    else:
        return s


def clean_tags(raw):
    out = []
    if raw is None:
        return out
    for p in re.split(r"[,;]", raw):
        p = p.strip().lower()
        p = re.sub(r"[^a-z0-9_-]", "", p)
        if p != "" and p not in out:
            out.append(p)
    return out


def score(t, today):
    # higher = more urgent
    n = 0
    if t.priority.value == "high":
        n = n + 30
    elif t.priority.value == "medium":
        n = n + 20
    else:
        n = n + 10
    if t.due_date is not None:
        d = (t.due_date - today).days
        if d < 0:
            n = n + 50
        elif d == 0:
            n = n + 40
        elif d <= 3:
            n = n + 25
        elif d <= 7:
            n = n + 10
    if t.done:
        n = 0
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
