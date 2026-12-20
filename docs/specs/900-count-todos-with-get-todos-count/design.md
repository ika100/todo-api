# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, not `len(list_todos())`: the point of the endpoint is to avoid loading every row (AC-900.1, AC-900.2).
- `GET /todos/count` is a static route on the existing `/todos` router. No `GET /todos/{id}` exists, so there is no route-order conflict for GET.
- `PATCH`/`DELETE /todos/count` get no handler of their own: the existing `/{todo_id}` routes receive `"count"`, `parse_id` rejects it as not a UUID and they answer `404 todo_not_found`, exactly as today (AC-900.3). The new route must not register `PATCH` or `DELETE`, otherwise Starlette would match it first and answer `405`.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` → `200`, `Content-Type: application/json`, body `{"count": int}` with `count >= 0` the number of rows in `todos` (AC-900.1, AC-900.2). No query parameters; unknown ones are ignored.

`PATCH /todos/count` (any body that passes `parse_patch`, e.g. `{"done": true}`) and `DELETE /todos/count` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). `PATCH /todos/count` with an invalid body keeps today's behavior (`422 invalid_request`, body is parsed before the id).

Database unreachable → `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, via the existing `db.run` path, like every other `/todos` endpoint.

All other endpoints are unchanged.

## Data

No schema change. Query: `SELECT count(*) FROM todos`.
