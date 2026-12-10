# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the point of the endpoint (Problem) is to avoid transferring every row.
- Only a `GET` route is added at `/todos/count`. `PATCH`/`DELETE /todos/count` keep falling through to the existing `/{todo_id}` routes, where `parse_id("count")` is `None` and the answer is the existing `404 todo_not_found` (AC-900.3). No special-casing, so the id routes stay unchanged.
- No new dependency, configuration, schema or gitops change (Non-goals). No ADR: the choice is feature-local.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler, runs `count_todos` through `request.app.state.db.run` | changed |
| `README.md` | endpoint list gains `GET /todos/count` | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2). Exactly one key, `count`, an integer (not a string).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, the same as every other `/todos` route (via `db.run` and the existing `DatabaseUnavailable` handler).
- Other methods on the path, unchanged behaviour (AC-900.3):
  - `PATCH /todos/count` with a valid body such as `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
  - `DELETE /todos/count` → `404` with the same body.
  - `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` are unchanged.

Pseudocode:

```python
# repository.py
async def count_todos(conn: AsyncConnection) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()
    return int(row[0]) if row else 0

# router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change; reads the existing `todos` table.
