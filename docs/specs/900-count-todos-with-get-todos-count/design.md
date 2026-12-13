# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count comes from one `SELECT count(*) FROM todos` in `repository.count_todos`, not from `len(list_todos())`: the point of the endpoint is to avoid loading every row (Problem).
- Only `GET` is registered on `/todos/count`. `PATCH` and `DELETE /todos/count` keep matching the existing `/todos/{todo_id}` routes, where `parse_id("count")` returns `None` and the handlers raise the existing `todo_not_found` 404 (AC-900.3). No special-casing of the literal `count` is added to those handlers. Starlette treats a path-only match as partial and keeps looking for a full match, so registering `GET /todos/count` does not turn those requests into `405`.
- The route goes through `request.app.state.db.run(...)` like every other route, so an unreachable database gives the existing `503 unavailable` body with no new code.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached (the existing behaviour of every `/todos` route).

`PATCH /todos/count` (any body that passes `parse_patch`, e.g. `{"done": true}`) and `DELETE /todos/count`:

- `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, the same as for any unknown id (AC-900.3).

No other endpoint changes: `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`, `/health`, `/ready` stay as they are.

## Data

No schema change. Query: `SELECT count(*) FROM todos`, scalar result as an `int`.
