# Design — 900 Count the todos with GET /todos/count

## Decisions

- **The count is one `SELECT count(*) FROM todos`** run through the existing `db.run` (same deadline, lazy schema creation, error mapping). Counting in Python after `list_todos` would download the rows the feature exists to avoid (AC-900.1, AC-900.2).
- **Only `GET` is registered on `/todos/count`.** `PATCH` and `DELETE` keep reaching the existing `/{todo_id}` routes: Starlette prefers a full method-and-path match over a path-only match, so `PATCH /todos/count` and `DELETE /todos/count` reach `patch_todo` / `delete_todo`, where `parse_id("count")` is `None` and the answer is `404 todo_not_found` (AC-900.3). No `405`, no special case, no change to the other handlers.
- No ADR: every decision is local to this feature. No schema, configuration or gitops change (spec non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters; any given are ignored, no request body read)

- `200`, `Content-Type: application/json`, body exactly `{"count": <int>}`: a non-negative JSON integer, no other keys. `{"count": 0}` when no todos exist, including a database whose `todos` table has not been created yet (AC-900.1, AC-900.2).
- Database unavailable → `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, exactly like `GET /todos` (spec 001 contract).

`PATCH /todos/count` (any body, e.g. `{"done": true}`) and `DELETE /todos/count` → unchanged behaviour of the id routes: the body is validated first for PATCH (an invalid body keeps answering `422` as today), then the non-UUID id gives `404 {"error": {"code": "todo_not_found", "message": <MSG_TODO_NOT_FOUND>}}`, without touching the database (AC-900.3). `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` do not change.

## Data

No change. Query: `SELECT count(*) FROM todos` (bound to no parameters), read as `int`.
