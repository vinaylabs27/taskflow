from app.legacy_utils import clean_tags, fmt, score


def test_fmt_styles():
    assert fmt("a", 1) == "[a]"
    assert fmt("a", 2) == "(a)"
    assert fmt("a", 3) == "<a>"
    assert fmt("a", 0) == "a"


def test_clean_tags_strips_lowercases_and_dedupes():
    assert clean_tags([" Bug ", "bug", "", "Docs"]) == ["bug", "docs"]


def test_score_values():
    assert score({"done": True}) == 0
    assert score({"done": False}) == 1
    assert score({"done": False, "due": "x", "tags": ["a"]}) == 4
    assert score({"done": False, "tags": ["a"]}) == 2
