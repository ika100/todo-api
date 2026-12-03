# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the endpoint exists so that nobody transfers the whole list (Problem), and that includes the service itself.
- `GET /todos/count` is a static route on the existing `/todos` router. No `GET /todos/{id}` route exists, so the new route shadows nothing. `PATCH /todos/count` and `DELETE /todos/count` keep reaching the existing `/{todo_id}` handlers, where `parse_id("count")` returns `None` and they answer `todo_not_found` (AC-900.2). This needs no code change and none is made.
- No new module, dependency, configuration, schema or gitops change (Non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int>}` where `count` is a non-negative JSON integer equal to the number of rows in `todos` (AC-900.1, AC-900.2). Example: `{"count": 3}`; with no todos `{"count": 0}`.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached, the same as every other `/todos` endpoint (goes through `app.state.db.run`).

Unchanged and asserted by AC-900.2:

- `PATCH /todos/count` with body `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` keep their contracts (specs 001, 002).

Pseudocode:

```python
# repository.py
async def count_todos(conn) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()
    return int(row[0])

# router.py
@router.get("/count")
async def count_todos(request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```
