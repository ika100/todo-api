# Design — 900 Count the todos with GET /todos/count

Builds on [001's design](../001-todo-rest-api-list-create-mark-done-not/design.md) (error body, database deadline, test harness). Everything there stays valid.

## Decisions

- **Count in Postgres with `SELECT count(*)`**, not `len(list_todos())`: no rows are loaded or serialized, which is the point of the endpoint.
- **Register only `GET` on the literal path `/todos/count`.** Starlette treats a path match with another method as partial and keeps looking, so `PATCH` and `DELETE /todos/count` still reach the `/{todo_id}` routes, where `count` is not a UUID and gives `404 todo_not_found` (AC-900.3). No code is needed for that, and no catch-all methods may be added to the new route.
- **Reuse `Database.run`**, so the deadline and the `503` mapping are the same as for `GET /todos`.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` route | changed |

## Contract

`GET /todos/count` takes no parameters; a query string is ignored.

| Condition | Response | Criteria |
|---|---|---|
| database answers | `200`, `Content-Type: application/json`, body exactly `{"count": <int >= 0>}`: the number of all stored todos, done or not | AC-900.1, AC-900.2 |
| database unreachable or past the deadline | `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` | existing behaviour |

Unchanged (AC-900.3): `PATCH /todos/count` with a valid body and `DELETE /todos/count` answer `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`. All other endpoints stay as they are.

Acceptance tests use the existing `client` fixture of `tests/conftest.py`, which starts each test with no todos. AC-900.3 is a guard: its tests pass before the build.

## Data

No change and no migration.
