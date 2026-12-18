# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` through the existing `db.run` path (deadline, `503 unavailable` mapping, logging unchanged). Counting in Python over `list_todos` would download the rows the endpoint exists to avoid.
- `GET /todos/count` is a static, GET-only route on the existing `/todos` router. There is no `GET /todos/{id}`, so it shadows nothing. `PATCH` and `DELETE /todos/count` reach the existing `/{todo_id}` handlers, because Starlette prefers a route that matches both path and method over one that matches only the path. `parse_id("count")` fails, so those requests answer `404 todo_not_found` as for any non-UUID id (AC-900.3). No id handler changes.
- No ADR: every decision stays inside this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed (one function added) |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed (one route added) |

## Contract

`GET /todos/count` with no body and no query parameters:

- `200`, `Content-Type: application/json`, body `{"count": <int>}` where the value is a non-negative integer equal to the number of rows in `todos` (AC-900.1, AC-900.2). Example: `{"count": 3}`, or `{"count": 0}` when there are no todos. The body has no other fields.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, the same as `GET /todos`.
- Other methods on `/todos/count`:
  - `PATCH /todos/count` with a valid body (for example `{"done": true}`): `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3).
  - `DELETE /todos/count`: `404` with the same `todo_not_found` body (AC-900.3).
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` do not change (AC-900.3).

## Data

No schema change. The query is `SELECT count(*) FROM todos`, with no parameters.
