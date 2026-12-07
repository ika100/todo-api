# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the point of the endpoint is to avoid moving every row (Problem). No schema change, no index (Non-goals).
- The route is a GET-only `@router.get("/count")` in the existing `todos/router.py`; there is no `GET /todos/{id}`, so nothing it could shadow for GET. For `PATCH`/`DELETE /todos/count` Starlette sees only a partial (path-only) match on the GET route and keeps looking, so the existing `/{todo_id}` routes still answer them: `parse_id("count")` fails and they raise `todo_not_found` 404, unchanged (AC-900.2). No change to the PATCH/DELETE handlers.
- The read goes through `request.app.state.db.run(...)` like every other route, so the existing database deadline and `503 unavailable` mapping apply unchanged.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; exactly one key, `count` is a JSON integer (AC-900.1, AC-900.2).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable (existing behaviour of every route).

Unchanged, now asserted for the literal id `count` (AC-900.2):

- `PATCH /todos/count` with body `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- Other methods on `/todos/count` (e.g. `POST`, `PUT`) → `405` `method_not_allowed`, as for any id path today.

All other endpoints are unchanged.

## Data

None. Reads the existing `todos` table.
