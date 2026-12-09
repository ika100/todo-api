# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the database, not `len(list_todos())`: the point of the endpoint is not to load every row (Problem).
- The route is `@router.get("/count")` on the existing `/todos` router. No `GET /todos/{id}` route exists, so nothing shadows it; `PATCH`/`DELETE /todos/count` keep falling through to the `{todo_id}` routes, where `parse_id("count")` fails and the existing `todo_not_found` 404 is raised (AC-900.3). No change to those handlers.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`: the number of rows in `todos` (AC-900.1, AC-900.2).
- Database unreachable: the same error the other `/todos` endpoints return through `app.state.db.run` (unchanged behaviour).

`PATCH /todos/count` with a valid body (e.g. `{"done": true}`) and `DELETE /todos/count`: `404` with the existing `todo_not_found` error body, identical to any unknown id (AC-900.3). All other endpoints unchanged.

## Data

No schema change.
