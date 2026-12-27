# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` through the existing `Database.run`, not `len(list_todos())`: the point of the endpoint is to not load the list (Problem), and `run` already gives the deadline, rollback and `503` mapping of spec 001/002.
- Only a `GET` route is added on `/todos/count`. `PATCH` and `DELETE` on that path keep reaching the existing `/todos/{todo_id}` handlers, where `"count"` fails `parse_id` and answers `404 todo_not_found` (AC-900.3). Starlette keeps searching after a method-only (partial) match, so the full match on `/todos/{todo_id}` wins whatever the route order; no `PATCH`/`DELETE` handler and no special case for `"count"` may be added.
- No ADR: every decision is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |
| `README.md` | endpoint list gains the count line | changed |

## Contract

`GET /todos/count` (no query parameters, no body; any query string is ignored)

- `200`, `Content-Type: application/json`, body exactly `{"count": <int>}`, where `count` is the number of rows in `todos` (`0` when empty) (AC-900.1, AC-900.2). No other fields.
- Database unreachable or past the deadline: the existing `503` error of spec 001 (same code, message and format as `GET /todos`), via `Database.run`.

`PATCH /todos/count` (any body that `parse_patch` accepts, e.g. `{"done": true}`) and `DELETE /todos/count`: unchanged `404` with the existing error body for `todo_not_found`, identical to any other non-UUID id (AC-900.3). A `PATCH` body that `parse_patch` rejects keeps its existing `422`-class answer, as for any id, because validation runs before `parse_id` (spec 002 rule order).

All other endpoints and their answers are unchanged (AC-900.3).

Pseudocode:

```python
# repository.py
async def count_todos(conn: AsyncConnection) -> int:
    cur = await conn.execute("SELECT count(*) FROM todos")
    row = await cur.fetchone()
    return int(row[0]) if row else 0

# router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change, no migration, no new configuration (non-goals).
