# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, not `len(list_todos())`. The endpoint exists so that nobody has to load the whole list, and that holds for the server too (AC-900.1, AC-900.2).
- `GET /todos/count` is a static route on the existing `/todos` router. No `GET /todos/{todo_id}` route exists, so nothing can shadow it. `PATCH`/`DELETE /todos/{todo_id}` stay as they are: `parse_id("count")` returns `None`, so they already answer `404 todo_not_found` (AC-900.3). No `PATCH` or `DELETE` handler is added for `/count`.
- No new dependency, no schema change, no config and no gitops change (non-goals).

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` → `200`, `Content-Type: application/json`, body `{"count": <int ≥ 0>}` with no other fields (AC-900.1, AC-900.2). The request takes no query parameters and no body; any it gets are ignored.

Errors come from the existing paths: an unreachable database gets the same error answer as `GET /todos` (through `app.state.db.run`).

Unchanged (AC-900.3): `PATCH /todos/count` with a valid body such as `{"done": true}` and `DELETE /todos/count` → `404`, the existing `todo_not_found` error body, the same as for any unknown id. `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` keep their behaviour.

Pseudocode:

```
repository.count_todos(conn) -> int:
    row = await (await conn.execute("SELECT count(*) FROM todos")).fetchone()
    return int(row[0])

@router.get("/count")
async def count_todos(request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```
