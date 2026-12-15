# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through the existing `app.state.db.run`, so it shares the database deadline and the `503 unavailable` answer of every other route. No new module, no schema change.
- The route is `@router.get("/count")` on the existing `/todos` router and is registered for `GET` only. Starlette resolves `PATCH`/`DELETE /todos/count` past the GET-only route (method mismatch is a partial match) to the existing `/{todo_id}` handlers, where `parse_id("count")` fails and the existing `todo_not_found` 404 is answered (AC-900.3). Registering it for other methods would break that guard.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int ≥ 0>}`: the number of rows in `todos` (AC-900.1 with three todos → `{"count": 3}`, AC-900.2 with none → `{"count": 0}`).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable, as for `GET /todos`.

`PATCH /todos/count` (any body, e.g. `{"done": true}`) and `DELETE /todos/count`: unchanged, `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). All other endpoints are unchanged.

## Data

None: reads the existing `todos` table.
