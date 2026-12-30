# Design — 900 Count the todos with GET /todos/count

Builds on [001's design](../001-todo-rest-api-list-create-mark-done-not/design.md). Everything there stays valid.

## Decisions

- **Count in the database.** `SELECT count(*) FROM todos` through the existing `Database.run`, not `len(list_todos())`: no rows are transferred, and the deadline and 503 mapping are inherited.
- **A GET-only literal route next to `PATCH` and `DELETE /todos/{todo_id}`.** The router matches path and method together, so `PATCH` and `DELETE /todos/count` still reach the id routes, where `parse_id("count")` gives the existing 404 (AC-900.3). No special case for `count` is added.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` | changed |

## Contract

### `GET /todos/count`

No parameters, no body; query parameters are ignored.

| Condition | Response | Criteria |
|---|---|---|
| database answers | `200`, `Content-Type: application/json`, body exactly `{"count": <int >= 0>}`: the number of all todos, done or not | AC-900.1, AC-900.2 |
| database unreachable or too slow | `503 unavailable`, as for `GET /todos` in 001 | inherited |

### `PATCH /todos/count`, `DELETE /todos/count`

Unchanged: `404` with 001's error body, code `todo_not_found`, message `This todo no longer exists` (AC-900.3). `PATCH` validates the body before the id, so an invalid body is still a `422`.

## Data

No change, no migration.
