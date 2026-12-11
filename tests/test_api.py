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
