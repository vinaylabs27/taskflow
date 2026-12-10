from datetime import date

from pydantic import BaseModel


class Task(BaseModel):
    id: int
    title: str
    done: bool = False
    due_date: date | None = None
    tags: list[str] = []


class TaskIn(BaseModel):
    title: str
    due_date: date | None = None
    tags: list[str] = []
