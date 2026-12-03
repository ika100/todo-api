# Design — 900 Count the todos with GET /todos/count

Builds on [001's design](../001-todo-rest-api-list-create-mark-done-not/design.md) and [002's design](../002-change-a-todo-s-title-through-patch/design.md). Everything there stays valid. The only changes are the ones listed here.

## Decisions

- **Count in the database with `SELECT count(*) FROM todos`.** It is one round trip, and no rows are sent to the app. Like every other operation it runs through `Database.run`, so the existing deadline and the `503 unavailable` mapping apply unchanged (AC-900.1, AC-900.2).
- **Add only a `GET` route for the literal path `/count`.** No `PATCH` or `DELETE` handler is registered for it. Starlette treats a path match with the wrong method as a partial match and keeps looking, so `PATCH /todos/count` and `DELETE /todos/count` still reach the `/{todo_id}` handlers. There, `parse_id("count")` is `None`, which gives `404 todo_not_found` exactly as for any non-UUID id. For PATCH the body is still validated first, as before (AC-900.2). No `405` is produced, because the `/{todo_id}` routes match these methods fully.
- **The route sits in `todos/router.py` next to the other `/todos` routes.** No new module.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` | changed |
| `README.md` | endpoint list gets the count line | changed |

```python
# todos/repository.py
async def count_todos(conn: AsyncConnection) -> int: ...  # SELECT count(*) FROM todos

# todos/router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse: ...  # JSONResponse({"count": n})
```

## Contract

### `GET /todos/count`

- `200`, `Content-Type: application/json`, body exactly `{"count": <int>}`: a non-negative JSON integer, the number of rows in `todos` (AC-900.1, AC-900.2). No other keys.
- No query parameters are read; any given are ignored (no filtering, no paging).
- Database unreachable or slower than the deadline: `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, as for every other endpoint.

### Unchanged

- `PATCH /todos/count`: rule order of 002's design. A valid body (`{"done": true}`) gives `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`. An invalid body still gives its `422` first.
- `DELETE /todos/count`: `404 todo_not_found`, same body.
- `GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`, the probes and the error body format do not change (AC-900.2).

### Test harness

No new fixtures. The acceptance tests go in a new file (e.g. `tests/test_todos_count.py`) and use the existing `tests/conftest.py` `client`. Existing test files are not modified.

## Data

No change. No migration.
