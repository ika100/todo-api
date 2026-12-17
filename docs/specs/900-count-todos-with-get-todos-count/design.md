# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` through the existing `db.run` path, not `len(list_todos())`: the point of the endpoint is not to load every row (Problem). It inherits the existing deadline, rollback and `503 unavailable` mapping unchanged.
- Only `GET` is registered on `/todos/count`. `PATCH` and `DELETE` on `/todos/count` keep falling through to the existing `/{todo_id}` routes, where `parse_id("count")` fails and the answer is `404 todo_not_found` (AC-900.3). No `GET /todos/{id}` route exists, so the static path cannot shadow or be shadowed by another GET route.
- No ADR: the choice is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body read)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; the integer is the number of rows in `todos` at query time (AC-900.1, AC-900.2). Example: `{"count": 3}`; empty table: `{"count": 0}`.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot answer within the existing deadline (same as `GET /todos`).

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with a valid body (e.g. `{"done": true}`) → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` behave exactly as before.

## Data

No schema change. Query: `SELECT count(*) FROM todos` (no parameters).
