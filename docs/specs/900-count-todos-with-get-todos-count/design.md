# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, run through `app.state.db.run` like every other query: no in-memory counter, no new state, so the service stays stateless (AC-900.1, AC-900.2).
- The route is a `GET` on the existing `/todos` router. There is no `GET /todos/{todo_id}`, so the literal path `/count` collides with nothing for `GET`. For `PATCH`/`DELETE`, Starlette only partially matches `GET /todos/count` (path matches, method does not) and keeps searching, so the existing `/{todo_id}` routes answer them: `parse_id("count")` fails and they raise the existing `todo_not_found` 404. No change to those handlers (AC-900.3).
- No ADR: the choice is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` (no query parameters, no body)

- `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}` (AC-900.1, AC-900.2).
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached, through the existing `DatabaseUnavailable` handler (same as `GET /todos`).

`PATCH /todos/count` and `DELETE /todos/count` keep today's behaviour: `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (for `PATCH`, after body validation, as for any unknown id) (AC-900.3). All other endpoints are unchanged.

Pseudocode:

```python
# repository.py
async def count_todos(conn) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()   # never None for count(*)
    return int(row[0])

# router.py
@router.get("/count")
async def count_todos_route(request) -> JSONResponse:
    return JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})
```

## Data

No schema change.
