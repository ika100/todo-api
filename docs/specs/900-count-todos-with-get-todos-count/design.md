# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list and counting it in Python: the endpoint exists to avoid transferring the list (Problem), and that applies inside the service as well.
- The route is a static `GET /count` on the existing `/todos` router. There is no `GET /todos/{todo_id}` route, so nothing can shadow it or be shadowed by it. `PATCH /todos/count` and `DELETE /todos/count` keep landing in the existing `/{todo_id}` handlers, where `parse_id("count")` fails and they answer `404 todo_not_found` as for any unknown id (AC-900.2). Those handlers do not change.
- The call goes through `request.app.state.db.run(...)` like every other route, so the existing 1 s database deadline and the `503 unavailable` mapping apply unchanged.
- No ADR: this choice only matters inside this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body):

- `200`, `Content-Type: application/json`, body `{"count": <int ≥ 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2). No other fields.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached within the deadline (existing behaviour of every todo route).
- Other methods on `/todos/count`:
  - `PATCH /todos/count` with a valid body (for example `{"done": true}`) → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.2). An invalid body still answers `422 invalid_request` first, as for any id.
  - `DELETE /todos/count` → `404` with the same `todo_not_found` body (AC-900.2).
  - `POST`/`PUT /todos/count` → `405 method_not_allowed`, unchanged.

Pseudocode:

```
count_todos(conn) -> int:
    row = await (await conn.execute("SELECT count(*) FROM todos")).fetchone()
    return int(row[0])

@router.get("/count")
count_todos(request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change (Non-goals).
