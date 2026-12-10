# TaskFlow

A small task tracker used as the practice project in the course "Agentic Coding with Claude Code".
It is a brownfield app on purpose: it has history, and some untidy old code.

- `app/` Python 3.12 + FastAPI service
- `tests/` pytest tests
- `web/` small TypeScript front end
- `app/legacy_utils.py` deliberately old helper functions

## Run it
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```
