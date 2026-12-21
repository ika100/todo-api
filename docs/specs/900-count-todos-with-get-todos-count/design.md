# Design — 900 Count the todos with GET /todos/count

## Decisions

- **The count is a `SELECT count(*) FROM todos` in the repository and goes through `Database.run`**, like every other route. It therefore inherits the existing deadline, the lazy schema creation and the error mapping (`503 unavailable`) without new code. Counting rows in Python after `list_todos` would bring back the download this spec removes.
- **Only `GET` is registered on `/todos/count`.** `PATCH` and `DELETE` keep matching the existing `/{todo_id}` routes. `"count"` does not parse as a UUID, so those routes answer `404 todo_not_found` the way they already do (AC-900.3). No guard code is needed, and adding any would change the existing endpoints.
- No ADR: this is a choice local to the feature. No new dependency, configuration, schema or gitops change (spec non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count`, no query parameters and no body.

- `200`, `Content-Type: application/json`, body `{"count": <int>}` with exactly the one key. `<int>` is a non-negative JSON integer, the number of rows in `todos` (AC-900.1, AC-900.2). If the table does not exist yet, the lazy schema creation in `Database.run` creates it first, so the answer is `{"count": 0}`.
- `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable. This is the same deadline and body as `GET /todos` (inherited from spec 001).
- Query parameters are ignored. Filtering is a non-goal.

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with any body that passes validation, e.g. `{"done": true}` → `404 {"error": {"code": "todo_not_found", "message": <MSG_TODO_NOT_FOUND>}}`, the same as for any non-UUID id. A body that fails validation keeps its existing `422` (validation runs before id parsing).
- `DELETE /todos/count` → `404 todo_not_found` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` are unchanged.

Pseudocode:

```python
# repository.py
async def count_todos(conn: AsyncConnection) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()          # always one row
    return int(row[0])

# router.py, registered before the /{todo_id} routes
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```
