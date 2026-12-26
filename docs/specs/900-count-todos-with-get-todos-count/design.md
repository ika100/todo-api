# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through the existing `db.run` (deadline, pool, `503 unavailable` mapping unchanged). It is not computed from `list_todos`, because that would read the whole table, which is the cost the spec removes.
- `GET /todos/count` is a new literal route on the existing `/todos` router. There is no `GET /todos/{id}` route, so nothing shadows it and route order does not matter.
- `PATCH /todos/count` and `DELETE /todos/count` get no new code (AC-900.3): `count` is not a UUID, so `parse_id` returns `None` and the existing handlers answer `404 todo_not_found`, as for any unknown id.
- No ADR: every choice is local to this endpoint.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |
| `README.md` | endpoint list | changed |

## Contract

`GET /todos/count` (no query parameters, no body; unknown query parameters are ignored)

- `200`, `Content-Type: application/json`, body `{"count": int}` where `count` is the number of rows in `todos`, `>= 0`, a JSON integer (AC-900.1, AC-900.2). No other fields.
- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable within the existing deadline (same as `GET /todos`).
- Other methods on `/todos/count`:
  - `PATCH /todos/count` with a valid body (e.g. `{"done": true}`) → `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). Body validation still runs first, exactly as for any other id.
  - `DELETE /todos/count` → `404` with the same `todo_not_found` body (AC-900.3).
  - `POST /todos/count` → `405` `{"error": {"code": "method_not_allowed", "message": "Method not allowed"}}` (unchanged generic handling).
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` do not change (AC-900.3).

Handler sketch:

```python
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change. Query: `SELECT count(*) FROM todos` (no parameters).
