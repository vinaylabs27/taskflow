# TaskFlow architecture

- `app/main.py` HTTP routes. Keep handlers thin.
- `app/filters.py` pure filter and sort functions (easy to unit test).
- `app/store.py` in-memory storage and sample data.
- `app/schemas.py` Pydantic models.
- `app/legacy_utils.py` old helpers still used by the routes.
- `web/` TypeScript list view that calls `GET /tasks`.
