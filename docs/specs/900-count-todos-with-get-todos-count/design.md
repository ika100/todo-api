# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through the existing `app.state.db.run`, so it inherits the database deadline and the `503 unavailable` answer like every other route. Counting in Python after `list_todos` would defeat the point of the endpoint (AC-900.1).
- The route is a static `GET /todos/count`. The router has no `GET /todos/{todo_id}`, so nothing is shadowed for GET. `PATCH /todos/count` and `DELETE /todos/count` stay on the id routes unchanged: `parse_id("count")` returns `None`, and they answer `404 todo_not_found` as for any unknown id (AC-900.2). No new error codes.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2). Example: `{"count": 3}`.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached in time (existing behaviour of every todos route).

Unchanged, stated because AC-900.2 tests it:

- `PATCH /todos/count` with `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`: no change.

## Data

No schema change. The query is `SELECT count(*) FROM todos`.
