from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_get_task(client):
    created = client.post("/tasks", json={"title": "Buy milk", "tags": ["Home, Errands"]})
    assert created.status_code == 201
    body = created.json()
    assert body["done"] is False
    assert body["tags"] == ["home", "errands"]
    assert client.get(f"/tasks/{body['id']}").json()["title"] == "Buy milk"


def test_list_tasks_returns_all(client):
    client.post("/tasks", json={"title": "A"})
    client.post("/tasks", json={"title": "B", "priority": "high"})
    titles = [t["title"] for t in client.get("/tasks").json()]
    assert titles == ["B", "A"]


def test_update_and_delete(client):
    task_id = client.post("/tasks", json={"title": "Old"}).json()["id"]
    patched = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert patched.json()["done"] is True
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_validation_rejects_empty_title(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422


def add_task_due_in(client: TestClient, title: str, days: int) -> None:
    """Create a task through the API that is due `days` days from today."""
    due = (date.today() + timedelta(days=days)).isoformat()
    client.post("/tasks", json={"title": title, "due_date": due})


def test_due_soon_default_returns_next_three_days(client: TestClient) -> None:
    add_task_due_in(client, "Day 3", 3)
    add_task_due_in(client, "Today", 0)
    add_task_due_in(client, "Day 4", 4)
    response = client.get("/tasks/due-soon")
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Today", "Day 3"]


def test_due_soon_days_1_returns_today_and_tomorrow(client: TestClient) -> None:
    add_task_due_in(client, "Day 2", 2)
    add_task_due_in(client, "Tomorrow", 1)
    add_task_due_in(client, "Today", 0)
    response = client.get("/tasks/due-soon", params={"days": 1})
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Today", "Tomorrow"]


@pytest.mark.parametrize("days", ["0", "31", "abc"])
def test_due_soon_rejects_invalid_days(client: TestClient, days: str) -> None:
    response = client.get("/tasks/due-soon", params={"days": days})
    assert response.status_code == 422
    assert [e["loc"] for e in response.json()["detail"]] == [["query", "days"]]
