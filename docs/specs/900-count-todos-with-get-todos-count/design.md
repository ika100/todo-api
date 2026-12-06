# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, not `len(list_todos())`, because the endpoint exists to avoid loading the list (AC-900.1).
- Only a `GET` route is registered on `/todos/count`. `PATCH /todos/count` and `DELETE /todos/count` keep falling through to the existing `/{todo_id}` routes. There, `parse_id("count")` returns `None` and the routes answer `404 todo_not_found`, exactly as for any unknown id (AC-900.2). Starlette prefers a full method+path match over a path-only match, so registration order does not matter. The route is still declared before the id routes so that a future `GET /{todo_id}` cannot shadow it.
- The request runs through `request.app.state.db.run` like every other route, so it uses the same deadline and the same `503 unavailable` mapping when the database is unreachable. Nothing new is added for this.
- No ADR, because every decision is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200` with `Content-Type: application/json` and body `{"count": int}`, where `count >= 0` is the number of rows in `todos` at query time (AC-900.1, AC-900.2).
- `503` with `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable. This is the existing behaviour shared by every `/todos` route.

`PATCH /todos/count` with a valid body (for example `{"done": true}`) and `DELETE /todos/count` answer `404` with `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, unchanged from today (AC-900.2). `PATCH /todos/count` with an invalid body still answers `422` first, because the body is parsed before the id, as in spec 002.

All other endpoints stay unchanged.

## Data

No schema change. The handler reads `todos` only.
