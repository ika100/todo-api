# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, never by loading the list: the endpoint exists to avoid transferring every row (Problem, AC-900.1, AC-900.2).
- The route is a plain `GET /count` on the existing `/todos` router, so it goes through the same `app.state.db.run` deadline and error handlers as every other todo route. No new module, no dependency, no schema change (Non-goals).
- No `PATCH`/`DELETE` handler is added for `/todos/count`. Starlette prefers a full path+method match over a path-only match, so `PATCH /todos/count` and `DELETE /todos/count` still reach `/{todo_id}`; `parse_id("count")` returns `None` and they answer `404 todo_not_found` exactly as today (AC-900.3). That is why the route must not get a catch-all method list, and why no `GET /{todo_id}` may be added in this spec.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`. Exactly one key; `count` is a JSON integer (AC-900.1: `{"count": 3}`; AC-900.2: `{"count": 0}`).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached, as for every other todo route.

Unchanged (AC-900.3, guard):

- `PATCH /todos/count` with `{"done": true}` → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → `404` with the same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` keep their current contract.

## Data

No change. `count(*)` on table `todos`.
