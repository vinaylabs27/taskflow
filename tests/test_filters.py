from app import filters
from app.schemas import Priority
from tests.conftest import TODAY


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


def test_exclude_completed_drops_done_tasks(sample_tasks):
    sample_tasks[1] = sample_tasks[1].model_copy(update={"done": True})
    assert [t.id for t in filters.exclude_completed(sample_tasks)] == [1, 3]


def test_exclude_completed_keeps_all_when_none_done(sample_tasks):
    assert [t.id for t in filters.exclude_completed(sample_tasks)] == [1, 2, 3]


def test_list_tasks_hides_completed_by_default(client):
    client.post("/tasks", json={"title": "Open"})
    done_id = client.post("/tasks", json={"title": "Finished"}).json()["id"]
    client.patch(f"/tasks/{done_id}", json={"done": True})
    titles = [t["title"] for t in client.get("/tasks").json()]
    assert titles == ["Open"]


def test_list_tasks_include_completed_returns_everything(client):
    client.post("/tasks", json={"title": "Open"})
    done_id = client.post("/tasks", json={"title": "Finished"}).json()["id"]
    client.patch(f"/tasks/{done_id}", json={"done": True})
    titles = [t["title"] for t in client.get("/tasks?include_completed=true").json()]
    assert sorted(titles) == ["Finished", "Open"]


def test_sort_unknown_key_raises(sample_tasks):
    try:
        filters.sort_tasks(sample_tasks, "colour")
    except ValueError as exc:
        assert "unknown sort key" in str(exc)
    else:
        raise AssertionError("expected ValueError")
