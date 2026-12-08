# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the endpoint exists to avoid transferring the rows (Problem). It runs through `app.state.db.run` like every other query, so the deadline, the `503` mapping and the rollback behaviour of spec 001/002 apply unchanged.
- The route is `@router.get("/count")` in the existing `todos/router.py`. There is no `GET /todos/{id}`, so no route shadows it. `PATCH` and `DELETE` on `/todos/count` keep matching `/{todo_id}`, where `parse_id("count")` returns `None` and the existing `404 todo_not_found` is raised (AC-900.3). No code is added for the guard.
- No ADR: every decision is local to this feature. No schema, configuration or gitops change (Non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: exactly one key, an integer (never a string), the number of rows in `todos` (AC-900.1, AC-900.2).
- Database unreachable or over the deadline: the existing `503` error of spec 001, unchanged.

`PATCH /todos/count` (any body that passes PATCH validation, e.g. `{"done": true}`) and `DELETE /todos/count`: `404` with the existing error body `{"error": {"code": "todo_not_found", "message": <MSG_TODO_NOT_FOUND>}}` as for any unknown id (AC-900.3). An invalid PATCH body still answers its validation error first, as today. All other endpoints are unchanged.

## Data

No change. Query: `SELECT count(*) FROM todos` (no parameters), read with `fetchone()`, returned as `int`.
