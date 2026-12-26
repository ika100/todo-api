# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in Postgres with `SELECT count(*) FROM todos`, not by loading the list and taking `len()`: the point of the endpoint is to not move the rows (Problem).
- Only `GET` is registered on `/todos/count`. `PATCH` and `DELETE` on `/todos/count` keep falling through to the existing `/{todo_id}` routes, where `parse_id("count")` returns `None` and the existing `todo_not_found` 404 is raised (AC-900.3). No special casing is added, so the id routes stay unchanged.
- The query runs through the existing `request.app.state.db.run(...)`, so database errors, timeouts and the unreachable-database behaviour are the same as for `GET /todos`.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; exactly one key, `count`, a JSON integer (AC-900.1, AC-900.2).
- Database failures answer exactly as `GET /todos` does today (existing error format, unchanged).

`PATCH /todos/count` (any body that is valid for `PATCH /todos/{id}`, e.g. `{"done": true}`) and `DELETE /todos/count`

- `404` with the existing `todo_not_found` error body, identical to an unknown id (AC-900.3). An invalid PATCH body keeps the existing validation answer, since body validation runs before id parsing today.

All other endpoints are unchanged (AC-900.3).

## Data

No schema change. Query: `SELECT count(*) FROM todos` (returns `bigint`, mapped to Python `int`).
