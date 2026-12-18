import logging
from datetime import date

from fastapi import FastAPI, HTTPException, Query

from app import filters
from app.legacy_utils import clean_tags, fmt, score
from app.schemas import Priority, Task, TaskCreate, TaskUpdate
from app.store import seed, store

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("taskflow")

app = FastAPI(title="TaskFlow", version="0.1.0")
seed(store)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    priority: Priority | None = None,
    tag: str | None = None,
    q: str | None = None,
    overdue: bool = False,
    include_completed: bool = False,
    sort: str = Query("priority", pattern="^(priority|title|due)$"),
) -> list[Task]:
    log.info("listing tasks sort=%s overdue=%s", sort, overdue)
    tasks = filters.filter_open(store.all(), include_completed)
    if priority:
        tasks = filters.filter_by_priority(tasks, priority)
    if tag:
        tasks = filters.filter_by_tag(tasks, tag)
    if q:
        tasks = filters.search_tasks(tasks, q)
    if overdue:
        tasks = filters.filter_overdue(tasks)
    return filters.sort_tasks(tasks, sort)


# Declared before /tasks/{task_id} so that route does not capture "due-soon".
@app.get("/tasks/due-soon", response_model=list[Task])
def list_due_soon(days: int = Query(3, ge=1, le=30)) -> list[Task]:
    """List open tasks due within the next `days` days, earliest first."""
    return filters.filter_due_soon(store.all(), days)


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(data: TaskCreate) -> Task:
    data.tags = clean_tags(",".join(data.tags))
    task = store.add(data)
    log.info("created task %s: %s", task.id, fmt(task, 1))
    return task


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    task = store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.get("/tasks/{task_id}/urgency")
def task_urgency(task_id: int) -> dict[str, int]:
    task = store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task_id, "score": score(task, date.today())}


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, data: TaskUpdate) -> Task:
    task = store.update(task_id, data)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    if not store.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
