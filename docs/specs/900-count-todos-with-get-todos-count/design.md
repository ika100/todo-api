# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through `app.state.db.run` like every other query, so it shares the deadline, the `503 unavailable` mapping and the pool (AC-900.1, AC-900.2).
- Only a `GET` route is registered on `/todos/count` (`@router.get("/count")`), never `api_route` with several methods. Starlette picks the first route that fully matches path and method, so `PATCH /todos/count` and `DELETE /todos/count` keep fully matching `/{todo_id}`; `parse_id("count")` returns `None` and they answer `404 todo_not_found` unchanged (AC-900.3). A `GET`-only route matches those methods only partially, so it never turns them into `405`.
- No ADR: every decision is local to this feature. No schema, configuration or gitops change (spec non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |
| `README.md` | endpoint list gains the count line | changed |

## Contract

`GET /todos/count` (no query parameters, no body read)
- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` at the time of the query. Three todos → `{"count": 3}` (AC-900.1); none → `{"count": 0}` (AC-900.2).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, exactly as `GET /todos`.

Unchanged (AC-900.3, guard):
- `PATCH /todos/count` with a valid body (e.g. `{"done": true}`) → `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`. An invalid body keeps its existing `422` (`invalid_request`, `title_required`, `title_too_long`) from spec 002, since body validation runs before the id check.
- `DELETE /todos/count` → the same `404 todo_not_found` body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`: no change.

Handler sketch:

```python
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No change. `count(*)` on `todos`; `SCHEMA_SQL` stays as is.
