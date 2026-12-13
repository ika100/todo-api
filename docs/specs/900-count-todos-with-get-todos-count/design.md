# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, not `len(list_todos())`: the point of the endpoint is to avoid loading every row (Problem).
- The route lives in the existing `todos/router.py` as `GET /todos/count`. There is no `GET /todos/{todo_id}`, so nothing shadows it. `PATCH`/`DELETE /todos/count` keep matching the existing `/{todo_id}` routes: Starlette prefers a full match (path and method) over the partial match of the `GET /count` route, so they answer `404 todo_not_found` instead of `405` (AC-900.3). No code change is needed for that guard.
- No new module, dependency, configuration, schema or gitops change (Non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`, the number of rows in `todos` (AC-900.1, AC-900.2). Exactly one key, `count`, a JSON integer.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached, as for every other todo route (existing `DatabaseUnavailable` handling via `app.state.db.run`).

`PATCH /todos/count` (any valid patch body, e.g. `{"done": true}`) and `DELETE /todos/count`:

- `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, identical to any other unknown or non-UUID id (AC-900.3). A `PATCH` with an invalid body keeps answering `422 invalid_request` as today, because the body is validated before the id.

All other endpoints (`GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`, `/health`, `/ready`) are unchanged.

Pseudocode:

```python
async def count_todos(conn) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()
    return int(row[0])

@router.get("/count")
async def count(request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```
