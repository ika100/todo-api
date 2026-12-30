# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, run through the existing `app.state.db.run` wrapper, so it gets the same deadline and `503 unavailable` behaviour as every other route.
- Only `GET /todos/count` is registered. `PATCH` and `DELETE` on `/todos/count` stay with the existing `/{todo_id}` routes: `count` is not a UUID, so `parse_id` returns `None` and they answer `404 todo_not_found` unchanged (AC-900.3). No `GET /todos/{todo_id}` route exists, so the static path cannot be shadowed and needs no ordering trick.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` → `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` (AC-900.1, AC-900.2). No query parameters; unknown ones are ignored.

`PATCH /todos/count` (any body that passes `parse_patch`, e.g. `{"done": true}`) and `DELETE /todos/count` → `404` with `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, identical to any unknown id (AC-900.3). An invalid PATCH body keeps answering `422 invalid_request` as today, because the body is parsed before the id.

Database unreachable → `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, as for the other routes.

## Data

No schema change.
