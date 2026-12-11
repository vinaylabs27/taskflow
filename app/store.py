"""In-memory task store. Swap for a database later; the API stays the same."""

from datetime import date, timedelta

from app.schemas import Priority, Task, TaskCreate, TaskUpdate


class TaskStore:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def add(self, data: TaskCreate) -> Task:
        task = Task(id=self._next_id, **data.model_dump())
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def all(self) -> list[Task]:
        return list(self._tasks.values())

    def update(self, task_id: int, data: TaskUpdate) -> Task | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        changes = data.model_dump(exclude_unset=True)
        updated = task.model_copy(update=changes)
        self._tasks[task_id] = updated
        return updated

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1


def seed(store: TaskStore, today: date | None = None) -> None:
    """Load a few sample tasks so the API is not empty on first run."""
    today = today or date.today()
    samples = [
        TaskCreate(title="Write release notes", priority=Priority.high,
                   due_date=today + timedelta(days=2), tags=["docs"]),
        TaskCreate(title="Fix login page typo", priority=Priority.low, tags=["web"]),
        TaskCreate(title="Review open pull requests", due_date=today, tags=["team"]),
        TaskCreate(title="Update dependencies", priority=Priority.low,
                   due_date=today - timedelta(days=3), tags=["chore"]),
    ]
    for item in samples:
        store.add(item)
    store.update(4, TaskUpdate(done=True))


store = TaskStore()
