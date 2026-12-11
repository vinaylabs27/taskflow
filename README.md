# TaskFlow

A small task tracker used as the practice repository for the Claude Code course labs.
Python 3.12 + FastAPI back end (`app\`), pytest tests (`tests\`), tiny TypeScript front end (`web\`).
Some code (`app\legacy_utils.py`) is deliberately old and untidy.

## Run on Windows (PowerShell)

```powershell
cd C:\labs\taskflow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for the interactive API page.

## Test and lint

```powershell
pytest
ruff check .
```

All tests pass on a fresh clone.

## Front end (optional)

```powershell
cd web
npm install
npm run check
```

`npm run check` runs the TypeScript compiler without producing files. Open `web\index.html`
after `npm run build` to see the list (the API must be running).

## Layout

| Path | Purpose |
|------|---------|
| `app\` | FastAPI service: `main.py`, `filters.py`, `store.py`, `schemas.py`, `legacy_utils.py` |
| `tests\` | pytest suite |
| `web\` | TypeScript front end |
| `docs\` | Notes and plans |
| `secrets\` | Fake placeholder files only |

Licence: MIT, VinayLabs.
