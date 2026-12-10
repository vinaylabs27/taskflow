from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_list_tasks_returns_sample_data():
    r = client.get("/tasks")
    assert r.status_code == 200
    assert len(r.json()) >= 4


def test_get_task_404():
    assert client.get("/tasks/999").status_code == 404


def test_create_task_cleans_tags():
    r = client.post("/tasks", json={"title": " New one ", "tags": [" Bug ", "bug"]})
    assert r.status_code == 201
    assert r.json()["tags"] == ["bug"]
