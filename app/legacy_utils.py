# old helpers, copied from the first version of the app. do not touch unless you have to.
def fmt(t, n):
    r = ""
    if n == 1:
        r = "[" + t + "]"
    elif n == 2:
        r = "(" + t + ")"
    elif n == 3:
        r = "<" + t + ">"
    else:
        r = t
    return r


def clean_tags(l):
    r = []
    for i in l:
        t = i.strip().lower()
        if t != "":
            if t not in r:
                r.append(t)
    return r


def score(t):
    n = 0
    if t.get("done"):
        n = n + 0
    else:
        n = n + 1
        if t.get("due"):
            n = n + 2
            if t.get("tags"):
                n = n + 1
        else:
            if t.get("tags"):
                n = n + 1
    return n


def summary(l):
    r = ""
    for i in l:
        r = r + i["title"] + "; "
    return r
