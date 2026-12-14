# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, run through the existing `Database.run` (same deadline, same `503 unavailable` path as every other endpoint), not a `len()` over `list_todos`: the point of the endpoint is to not load the list (Problem).
- `GET /todos/count` is a static route on the existing `/todos` router. No route conflicts with it: the router has no `GET /todos/{todo_id}`, so the two id routes stay `PATCH`/`DELETE /todos/{todo_id}` and `count` reaches them as an id that is not a UUID. `parse_id("count")` is `None`, so they answer `404 todo_not_found` unchanged (AC-900.3). No code change is needed for the guard.
- No ADR: a feature-local endpoint that follows the existing router/repository pattern.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int>}`: the number of rows in `todos`, a non-negative JSON integer (AC-900.1: `{"count": 3}` for three todos; AC-900.2: `{"count": 0}` for none, including a freshly started service on an empty database).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached within the deadline (existing behaviour of `Database.run`, unchanged).

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH`/`DELETE /todos/{todo_id}`: no change.

Pseudocode:

```
count_todos(conn) -> int:
    row = await (await conn.execute("SELECT count(*) FROM todos")).fetchone()
    return int(row[0])

@router.get("/count")
async def count(request) -> JSONResponse:
    return JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})
```

## Data

No schema change (Non-goals).
