# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is computed in the database with `SELECT count(*) FROM todos`, not by loading the list: the point of the endpoint is to avoid transferring every row (Problem).
- The route is a static path `GET /todos/count` on the existing `/todos` router. There is no `GET /todos/{id}` route, so nothing shadows it; `PATCH /todos/count` and `DELETE /todos/count` stay on the existing `/{todo_id}` routes, where `parse_id("count")` is `None` and they already answer `404 todo_not_found` (AC-900.3). No code path for those methods changes.
- No ADR: the choice is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` — the number of rows in `todos` at the time of the query (AC-900.1, AC-900.2). Exactly one key, `count`, an integer (not a string).
- Database unreachable: the same error answer the existing `GET /todos` gives (the shared `db.run` path), unchanged.

`PATCH /todos/count` with a valid body (e.g. `{"done": true}`) and `DELETE /todos/count`: `404` with the existing `todo_not_found` error body, byte-for-byte as for any unknown id (AC-900.3). `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` are unchanged.

Pseudocode:

```
@router.get("/count")
async def count_todos(request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change; reads the existing `todos` table.
