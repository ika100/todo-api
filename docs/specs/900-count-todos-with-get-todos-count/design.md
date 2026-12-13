# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through `app.state.db.run` like every other query, so it gets the same schema bootstrap, deadline and `503 unavailable` mapping as `GET /todos` without new code paths.
- Only a `GET` route is added at `/todos/count`. No `PATCH`/`DELETE` handlers for `count` are added: Starlette treats the `GET /count` route as a partial (method-only) match and keeps looking, so `PATCH /todos/count` and `DELETE /todos/count` still reach `/{todo_id}`, where `parse_id("count")` fails and the existing `todo_not_found` 404 is raised (AC-900.3). Adding a `405` for those methods would break the guard.
- No ADR: the feature is local and follows the existing router/repository pattern.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `@router.get("/count")` handler `count_todos(request) -> JSONResponse` | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; exactly one key, `count`, a JSON integer (AC-900.1, AC-900.2). Example: three todos → `{"count": 3}`; none → `{"count": 0}`.
- `503` with the existing error body `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable (same as `GET /todos`).

`PATCH /todos/count` (any body that passes `parse_patch`, e.g. `{"done": true}`) and `DELETE /todos/count`

- `404` with `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, unchanged from today (AC-900.3). All other endpoints are unchanged.

## Data

No schema change. Query: `SELECT count(*) FROM todos` (returns `bigint`, converted with `int(...)`).
