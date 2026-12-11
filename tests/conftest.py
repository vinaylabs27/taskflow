from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import Priority, Task
from app.store import store

TODAY = date(2026, 6, 15)


def make_task(id: int, title: str = "Task", **kw) -> Task:
    return Task(id=id, title=title, **kw)


@pytest.fixture()
def sample_tasks() -> list[Task]:
    return [
        make_task(1, "Write docs", priority=Priority.high,
                  due_date=TODAY + timedelta(days=1), tags=["Docs"]),
        make_task(2, "Fix bug", priority=Priority.low,
                  due_date=TODAY - timedelta(days=2), tags=["code"]),
        make_task(3, "Plan sprint", priority=Priority.medium, tags=["team", "docs"]),
    ]


@pytest.fixture()
def client() -> TestClient:
    store.clear()
    return TestClient(app)
