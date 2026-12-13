# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in `todos/repository.py`, run through the existing `app.state.db.run(...)` like every other query, so it gets the same deadline, schema bootstrap and `database_unavailable` handling as `GET /todos` (AC-900.1, AC-900.2).
- `GET /todos/count` is a new route in `todos/router.py`. No `GET /todos/{todo_id}` route exists, so it collides with nothing. `PATCH` and `DELETE /todos/count` are left to the existing `/{todo_id}` routes: `parse_id("count")` returns `None` and they raise `todo_not_found` (404). No new route or special case is added for them (AC-900.3).
- No ADR: the decision applies to this feature only.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `@router.get("/count") async def count_todos(request) -> JSONResponse` | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int ≥ 0>}`. The number of rows in `todos`, with no filtering. Three todos → `{"count": 3}` (AC-900.1). None → `{"count": 0}` (AC-900.2).
- Database unreachable or past the deadline: the same error response as `GET /todos`, produced by the existing `Database.run` / error handlers (unchanged).

`PATCH /todos/count` (for example with body `{"done": true}`) and `DELETE /todos/count` → `404` with the existing `todo_not_found` error body, the same as for any unknown id (AC-900.3). No other endpoint changes.

## Data

No schema change. The query is `SELECT count(*) FROM todos`, read with `fetchone()` and returned as an `int`.
