# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in Postgres with `SELECT count(*) FROM todos`, not by loading the list and taking `len()`: the point of the endpoint (Problem) is to avoid moving every row.
- The route is a GET-only `@router.get("/count")` in the existing `todos/router.py`. It registers no PATCH or DELETE handler for `/todos/count`, so those requests still reach the existing `/{todo_id}` handlers, where `parse_id("count")` fails and answers the existing `404 todo_not_found` (AC-900.3). Starlette prefers the route that matches both path and method over one that matches only the path, so registration order does not matter for PATCH/DELETE. The route is still declared before the `/{todo_id}` routes so it stays correct if a `GET /todos/{id}` is ever added.
- No new error codes, no config, no schema change, no gitops change (Non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` (AC-900.1: three todos give `{"count": 3}`; AC-900.2: none give `{"count": 0}`, also when the table has not been created yet, since the existing `db.run` ensures the schema the same way it does for `GET /todos`).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, through the existing `DatabaseUnavailable` handler, same as `GET /todos`.

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with a valid body (`{"done": true}`) gives `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` gives `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` keep their current behaviour.

Pseudocode:

```python
# repository.py
async def count_todos(conn: AsyncConnection) -> int:
    # SELECT count(*) FROM todos -> fetchone()[0]

# router.py
@router.get("/count")
async def count_todos_route(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No change: reads the existing `todos` table.
