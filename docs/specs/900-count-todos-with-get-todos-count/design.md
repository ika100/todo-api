# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is one `SELECT count(*) FROM todos` in the repository, run through `app.state.db.run` like every other query. Counting in Python after `list_todos` would load the whole table and defeat the point of the endpoint (Problem).
- The route is a literal `GET /count` on the existing `/todos` router, declared before the `/{todo_id}` routes. There is no `GET /todos/{id}` route, so nothing can shadow it. `PATCH` and `DELETE` on `/todos/count` keep matching the `/{todo_id}` routes: `parse_id("count")` returns `None`, which already answers `404 todo_not_found` (AC-900.2). The design adds no special case for the string `count`.
- No ADR, because every decision is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |
| `README.md` | endpoint list | changed |

## Contract

`GET /todos/count`, no query parameters and no request body.

- `200`, `Content-Type: application/json`, body `{"count": <int>}`. `count` is a non-negative JSON integer, the number of rows in `todos` at query time. The body has no other keys. Three todos give `{"count": 3}` (AC-900.1) and none give `{"count": 0}` (AC-900.2).
- `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached within the existing deadline, the same as `GET /todos`.
- Query parameters are ignored. There is no filtering or paging (non-goal).

Unchanged, and now part of this contract (AC-900.2):

- `PATCH /todos/count` with body `{"done": true}` → `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`.
- `DELETE /todos/count` → the same `404 todo_not_found` body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}` and their error bodies do not change.

Signatures:

```python
# repository.py
async def count_todos(conn: AsyncConnection) -> int: ...   # SELECT count(*) FROM todos

# router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse: ...  # JSONResponse({"count": n})
```

## Data

No schema change and no migration. `count(*)` on `todos` uses the existing table as it is.
