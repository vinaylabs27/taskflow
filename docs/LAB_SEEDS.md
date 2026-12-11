# Lab seeds (instructor reference)

Deliberate defects and starting points for later labs. Do not fix them in the practice repository itself.
Everything here is present on `main` at the start; the existing tests all pass.

## Seed 1: subtle bug for S8L5D (write failing tests, then fix)
`app/filters.py`, `filter_overdue`: it returns completed tasks too. A task that is `done` and past its due date
is listed as overdue. Existing tests do not cover it. Sample data includes one such task ("Update dependencies",
id 4): `GET /tasks?overdue=true` returns it.
Expected fix: add `and not t.done`. Learners write failing tests first (done + past due must not be returned).

## Seed 2: stack trace and log line for S8L9D (debug from trace)
`app/filters.py`, `sort_tasks(by="due")`: sorting with `key=lambda t: t.due_date` raises
`TypeError: '<' not supported between instances of 'NoneType' and 'datetime.date'` as soon as one task has no
due date. Reproduce: start the service (sample data has tasks without a due date) and call `GET /tasks?sort=due`.
Log line before the failure: `INFO taskflow.filters sorting 4 tasks by due date`, followed by the traceback
from uvicorn and `500 Internal Server Error`.
Expected fix: sort tasks without a due date last, for example `key=lambda t: (t.due_date is None, t.due_date or date.max)`.

## Seed 3: legacy module for S8L6D (refactor)
`app/legacy_utils.py`: cryptic names (`fmt`, `l`, `t`, `n`, `r`), nested if/elif chains, string concatenation, no
type hints or docstrings. Behaviour is pinned by `tests/test_legacy_utils.py` and used by `app/main.py`
(`clean_tags`, `fmt`, `score`). Refactor in small steps with tests green after each one. `summary` is unused.

## Seed 4: feature issue text for S7L4D (GitHub MCP)
**Title:** Hide completed tasks from the default task list

Completed tasks clutter the list. `GET /tasks` should hide tasks where `done` is true by default and accept
`include_completed=true` to show them again.

Acceptance criteria:
- Default `GET /tasks` excludes completed tasks
- `GET /tasks?include_completed=true` returns everything
- Filtering lives in `app/filters.py` with tests in `tests/test_filters.py`
- Existing tests keep passing

Labels: `enhancement`, `good first issue`

## Seed 5: capstone issue text for S11L1D
**Title:** Add due-date reminders: `GET /tasks/due-soon`

Users want to see what needs attention in the next few days.

Add `GET /tasks/due-soon?days=3` returning open (not done) tasks due within the next N days (default 3, maximum 30),
sorted by due date, earliest first. Tasks without a due date are excluded. Invalid `days` returns 422.

Acceptance criteria:
- New pure function in `app/filters.py` with unit tests
- Route in `app/main.py` placed so it does not clash with `/tasks/{task_id}`
- API tests for default, custom and invalid `days`
- `ruff check .` and `pytest` pass; a short note added to `README.md`
- Delivered as a pull request that references the issue

## Not seeded on purpose
The hide-completed feature itself is NOT implemented (built in S3L8D). There is no `CLAUDE.md` or `.claude`
folder (created in S4L6D). `secrets/` holds fake files only (S5L4D deny rules). No GitHub workflow is included (S9L3D adds it).
