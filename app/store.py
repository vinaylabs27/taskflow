from datetime import date, timedelta

from app.models import Task


def sample_tasks() -> list[Task]:
    today = date.today()
    return [
        Task(id=1, title="Write release notes", due_date=today + timedelta(days=2), tags=["docs"]),
        Task(id=2, title="Fix login typo", due_date=today - timedelta(days=3), tags=["bug"]),
        Task(id=3, title="Plan next sprint", tags=["planning"]),
        Task(
            id=4,
            title="Update dependencies",
            done=True,
            due_date=today - timedelta(days=5),
            tags=["chore"],
        ),
    ]


TASKS: list[Task] = sample_tasks()
