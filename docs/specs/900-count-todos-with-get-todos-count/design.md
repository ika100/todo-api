# Design — 900 Count the todos with GET /todos/count

Builds on [001's design](../001-todo-rest-api-list-create-mark-done-not/design.md) and [002's design](../002-change-a-todo-s-title-through-patch/design.md); both stay valid.

## Decisions

- **Postgres counts, not Python.** `SELECT count(*)` returns one number; reusing `list_todos` and `len()` would load every row.
- **`GET` only, on the literal path, declared before the `/{todo_id}` routes.** A route that matches the path but not the method is only a partial match, so routing continues and `PATCH`/`DELETE /todos/count` still reach the id routes, where `count` is not a UUID (AC-900.3). No extra handler is needed, and a later `GET /todos/{id}` cannot shadow the count.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` through `app.state.db.run` | changed |

## Contract

`GET /todos/count` takes no parameters; a query string or body is ignored.

| Condition | Response | Criteria |
|---|---|---|
| database answers | `200`, `Content-Type: application/json`, body exactly `{"count": <integer >= 0>}` | AC-900.1, AC-900.2 |
| database unreachable or past the operation deadline | `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, as on every todo route | existing behaviour |

The count includes done and not-done todos.

`PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` answer `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). An invalid `PATCH` body is still `422`, because the body is checked before the id. All other endpoints are unchanged.

## Data

No change, no migration.
