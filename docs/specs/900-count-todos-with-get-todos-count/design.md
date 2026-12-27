# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos` through the existing `db.run` path, not by loading the list: the point of the endpoint is to avoid materializing every row (Problem), and `db.run` gives the existing deadline and `503 unavailable` behaviour for free.
- Only `GET` is registered on `/todos/count`. `PATCH` and `DELETE` keep falling through to the existing `/{todo_id}` routes, where `parse_id("count")` returns `None` and the handlers answer `404 todo_not_found` (AC-900.3). No special-casing of the literal `count` in the id routes.
- No `GET /todos/{todo_id}` route exists, so the static `/count` path cannot be shadowed; it is still declared before the id routes in `router.py` so a later `GET /{todo_id}` cannot capture it.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` — the number of rows in `todos` (AC-900.1, AC-900.2). No other fields.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached within the deadline (existing behaviour of every todo route).

`PATCH /todos/count` (any body, including the valid `{"done": true}`) and `DELETE /todos/count`: unchanged, `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). An invalid PATCH body still answers `422 invalid_request` first, as for any id today.

All other endpoints are unchanged.

## Data

No schema change: `count(*)` over the existing `todos` table.
