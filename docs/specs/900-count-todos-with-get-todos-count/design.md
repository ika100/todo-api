# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the database, not `len()` of `list_todos`: it is what the endpoint exists for (no full transfer of the table, Problem).
- `GET /todos/count` is a static route on the existing `/todos` router, registered by method `GET` only. `PATCH` and `DELETE` on `/todos/count` keep falling through to the `/{todo_id}` routes, where `parse_id("count")` is `None` and the existing `todo_not_found` 404 answers (AC-900.3). No `GET /todos/{id}` route exists, so the static path shadows nothing.
- Database access goes through `request.app.state.db.run(...)` like every other route, so the existing deadline and the `503 unavailable` answer apply unchanged.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` — the number of rows in `todos` at the time of the request (AC-900.1: `{"count": 3}` for three todos; AC-900.2: `{"count": 0}` for none).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable (the existing behaviour of every todo route).

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with a valid body (e.g. `{"done": true}`) → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → the same `404` body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` keep their contract from specs 001 and 002.

## Data

No schema change; the query reads the existing `todos` table.
