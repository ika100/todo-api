# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the point of the endpoint is to avoid transferring every row (Problem).
- Only a `GET` route is added at `/todos/count`. No `GET /todos/{id}` route exists, so nothing is shadowed; `PATCH` and `DELETE /todos/count` keep hitting the existing `/{todo_id}` routes, where `parse_id("count")` returns `None` and the handlers raise `todo_not_found` (AC-900.2). No change is needed there.
- The call goes through `request.app.state.db.run(...)` like every other route, so the existing 503 `unavailable` behaviour on an unreachable database applies unchanged.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` — the number of todos stored (AC-900.1, AC-900.2). Exactly one key, `count`, an integer.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable (existing behaviour of every route).

Unchanged and asserted by AC-900.2:

- `PATCH /todos/count` with body `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` do not change.

## Data

No schema change. Query: `SELECT count(*) FROM todos`.
