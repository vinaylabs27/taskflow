# Plan: GET /tasks/due-soon (issue #8)

## Context
Issue #8: users want to see which open tasks need attention in the next few days. Add
`GET /tasks/due-soon?days=N` (default 3, maximum 30). It returns open tasks due within the next N
days, earliest due date first. Tasks with no due date are left out, and a bad `days` value returns
422. The work is delivered as a pull request from `feature/due-soon-reminders` that closes #8.

## Decisions (confirmed 2026-12-18)
- The function is `filter_due_soon(tasks, days=3, today=None)`, built like `filter_overdue`.
- Tasks due today are included. Overdue tasks are not.
- `days` must be between 1 and 30. Any other value returns 422.
- The route is declared above `/tasks/{task_id}`.
- The pure function gets unit tests. Tasks are built inline with `make_task`, and no new fixtures
  are added.
- Tasks with the same due date are ordered by id.

## 1. Pure function in `app/filters.py`
```python
def filter_due_soon(tasks: list[Task], days: int = 3, today: date | None = None) -> list[Task]:
    """Return open tasks due from today to today + days, earliest due date first."""
```
- `today = today or date.today()`, the same as `filter_overdue`, so tests can fix the date.
- A task is kept when it is not done, has a `due_date`, and
  `today <= due_date <= today + timedelta(days=days)`.
- Results are sorted inside the function with `key=lambda t: (t.due_date, t.id)`.
- The function does not reuse `sort_tasks(by="due")`. That function fails when a due date is None,
  and it writes to the log.
- The function raises `ValueError` if `days < 0`, which guards direct calls. The route checks the
  range itself.
- Add `timedelta` to the `datetime` import. Do not import `app/legacy_utils.py`.

## 2. Boundary rules
| Case | Included? |
|---|---|
| Due today | Yes |
| Due exactly today + N | Yes |
| Overdue (due before today) | No. `GET /tasks?overdue=true` already lists these. |
| Done | No |
| No due date | No |

## 3. Route in `app/main.py`
```python
@app.get("/tasks/due-soon", response_model=list[Task])
def list_due_soon(days: int = Query(3, ge=1, le=30)) -> list[Task]:
    """List open tasks due within the next `days` days, earliest first."""
    return filters.filter_due_soon(store.all(), days)
```
- The route goes directly after `list_tasks` and **before** `get_task` (`/tasks/{task_id}`).
- The order matters because Starlette matches routes in the order they are declared. If
  `/tasks/{task_id}` came first, it would capture `due-soon`. The `int` conversion would then fail
  and return 422, and FastAPI would not go on to try the later route.
- `Query(ge=1, le=30)` returns 422 for `0`, `31`, `-1` and `abc`.

## 4. Tests
**`tests/test_filters.py`** (unit tests using `TODAY`, `make_task` and `sample_tasks`):
- `test_filter_due_soon_includes_today_and_window_end`
- `test_filter_due_soon_excludes_beyond_window`
- `test_filter_due_soon_excludes_overdue` (with `sample_tasks`, only id 1 is returned)
- `test_filter_due_soon_excludes_done`
- `test_filter_due_soon_sorted_earliest_first` (tasks due on the same day are ordered by id)
- `test_filter_due_soon_negative_days_raises`

**`tests/test_api.py`** (uses the `client` fixture, with dates relative to `date.today()`):
- `test_due_soon_default_days`
- `test_due_soon_custom_days` (`?days=7`)
- `test_due_soon_rejects_invalid_days` (parametrized: `0`, `31`, `-1`, `abc` each return 422)
- `test_due_soon_not_shadowed_by_task_id` (expects 200 and a list, which guards the route order)

## 5. README.md note
Add a short "API highlights" section:
> `GET /tasks/due-soon?days=3` returns open tasks due between today and the next *days* days
> (1–30, default 3), earliest first. Overdue, completed and undated tasks are left out.

## 6. Delivery
- Commit as `feat: add GET /tasks/due-soon reminders (#8)`.
- Push `feature/due-soon-reminders` and open a PR into `main`. The PR body says `Closes #8`.
- Do not change anything in `web/`.

## Verification
- Run `pytest -q` and `ruff check .`.
- Manual check: start `uvicorn app.main:app` and call `GET /tasks/due-soon`. The seed data should
  return "Review open pull requests" (due today), then "Write release notes" (due in 2 days).
  `?days=0` and `?days=31` should return 422.

## Assumptions
- The last day of the window (today + N) is included.
- "Today" means the server's local `date.today()`.
- The API tests read the real date. A run that crosses midnight could fail, and that risk is
  accepted as low.
