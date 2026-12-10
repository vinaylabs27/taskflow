import logging

from fastapi import FastAPI, HTTPException

from app import filters
from app.legacy_utils import clean_tags, fmt, score
from app.models import Task, TaskIn
from app.store import TASKS

log = logging.getLogger("taskflow.filters")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="TaskFlow")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks(overdue: bool = False, tag: str | None = None, sort: str = "id") -> list[Task]:
    tasks = list(TASKS)
    if overdue:
        tasks = filters.filter_overdue(tasks)
    if tag:
        tasks = filters.filter_by_tag(tasks, tag)
    log.info("sorting %d tasks by %s date" % (len(tasks), sort))
    return filters.sort_tasks(tasks, by=sort)


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> Task:
    for t in TASKS:
        if t.id == task_id:
            return t
    raise HTTPException(status_code=404, detail="Task not found")


@app.post("/tasks", status_code=201)
def create_task(body: TaskIn) -> Task:
    new_id = max(t.id for t in TASKS) + 1
    task = Task(
        id=new_id,
        title=fmt(body.title.strip(), 0),
        due_date=body.due_date,
        tags=clean_tags(body.tags),
    )
    TASKS.append(task)
    return task


@app.get("/tasks/{task_id}/score")
def task_score(task_id: int) -> dict:
    t = get_task(task_id)
    return {"id": t.id, "score": score({"done": t.done, "due": t.due_date, "tags": t.tags})}
