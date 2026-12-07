# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through the existing `app.state.db.run(...)` like every other route: it reuses the deadline and the `503 unavailable` mapping, and no row is transferred (the point of the spec).
- The route is `@router.get("/count")` on the existing `/todos` router. There is no `GET /todos/{id}` route, so nothing can shadow it; `PATCH /todos/count` and `DELETE /todos/count` keep hitting the id routes, where `parse_id("count")` returns `None` and they answer `404 todo_not_found` unchanged (AC-900.2). The id routes are not touched.
- No ADR: a feature-local endpoint following existing patterns.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body) →

- `200`, `Content-Type: application/json`, body `{"count": <int ≥ 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2). No other fields.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable (the existing behaviour of every todo route).

Unchanged (AC-900.2): `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`. `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` do not change.

## Data

No schema change.
