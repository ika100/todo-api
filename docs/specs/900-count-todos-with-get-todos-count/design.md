# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list and counting in Python: the point of the endpoint is to avoid moving every row (Problem).
- The route is a static `GET /todos/count` on the existing `/todos` router. No `GET /todos/{id}` route exists, so there is no path ambiguity for `GET`. For `PATCH`/`DELETE /todos/count`, Starlette prefers the full match of `/{todo_id}` over the partial (method-mismatch) match of `/count`, so those requests keep reaching `patch_todo`/`delete_todo`, where `parse_id("count")` is `None` and the answer stays `404 todo_not_found` (AC-900.3). The coder must not add a `PATCH`/`DELETE` handler or a method-catching route on `/count`.
- No ADR: a feature-local read endpoint following the existing router/repository pattern.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler calling `count_todos` via `request.app.state.db.run` | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; `count` is a JSON integer, the number of rows in `todos` at query time (AC-900.1, AC-900.2).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, the same as every other `/todos` endpoint (existing `DatabaseUnavailable` handler, unchanged).

Unchanged by this feature (AC-900.3, guard):

- `PATCH /todos/count` with a valid body such as `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` keep their contracts from specs 001 and 002.

## Data

No schema change; reads the existing `todos` table.
