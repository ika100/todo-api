# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the point of the endpoint is to avoid materialising every row (Problem).
- Only `GET` is registered on `/todos/count`. `PATCH /todos/count` and `DELETE /todos/count` keep matching the existing `/{todo_id}` routes, where `parse_id("count")` fails and the existing `todo_not_found` 404 is answered (AC-900.3). Registering any other method on the literal path would turn those into `405` and break the guard.
- The new route goes through `request.app.state.db.run(...)` like every other route, so an unreachable database answers the existing `503 unavailable` error unchanged.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` → `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` (AC-900.1, AC-900.2). No query parameters; any given are ignored. No request body.

Errors (existing format `{"error": {"code": str, "message": str}}`):
- `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached (existing behaviour of every route).
- `PATCH /todos/count` with a valid body and `DELETE /todos/count` → `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, identical to any unknown id (AC-900.3).

All other endpoints are unchanged.

## Data

No schema change; reads the existing `todos` table.
