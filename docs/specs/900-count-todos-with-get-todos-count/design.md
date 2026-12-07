# Design — 900 Count the todos with GET /todos/count

Builds on [001's design](../001-todo-rest-api-list-create-mark-done-not/design.md) and [002's design](../002-change-a-todo-s-title-through-patch/design.md). Everything there stays valid. The only change is the one new route below.

## Decisions

- **Count in SQL, not in Python.** A new repository function `count_todos` runs `SELECT count(*) FROM todos` and returns an `int`. The endpoint exists so callers do not have to move the list (Problem), so the service does not load rows to count them either (AC-900.1, AC-900.2).
- **A literal `GET` route on the existing `/todos` router.** The router has no parametrized `GET`, so `GET /todos/count` cannot collide with an id route. The handler is still declared before the `/{todo_id}` routes, so that a later `GET /todos/{id}` cannot shadow it.
- **Only `GET` on `/count`.** The route is declared with `@router.get("/count")` only. Starlette tries routes in order and a path match with the wrong method is only a partial match, so `PATCH /todos/count` and `DELETE /todos/count` still reach the existing `/{todo_id}` handlers. There `parse_id("count")` returns `None`, so they answer `404 todo_not_found` exactly as for any non-UUID id, with no database access (AC-900.2). The task must not add any other method on `/count`.
- **The database runs through `Database.run`, as on every other route.** An unreachable or slow database gives the existing `503 unavailable` body within the existing deadline. No criterion of this spec names it; it is the inherited behaviour of all `/todos` routes.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler, declared before the `/{todo_id}` routes | changed |
| `README.md` | endpoint list gains `GET /todos/count` | changed |

Key signatures (types only):

```python
# todos/repository.py
async def count_todos(conn: AsyncConnection) -> int: ...  # SELECT count(*) FROM todos

# todos/router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse: ...
    # n = await request.app.state.db.run(repository.count_todos)
    # return JSONResponse({"count": n})
```

## Contract

### `GET /todos/count`

| Condition | Response | Criteria |
|---|---|---|
| database reachable | `200`, `Content-Type: application/json`, body exactly `{"count": <int>}`, where `<int>` is a JSON integer ≥ 0 equal to the number of rows in `todos` (the length `GET /todos` would return) | AC-900.1, AC-900.2 |
| database unreachable or past the deadline | `503`, body `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` | inherited from 001 |

- The body has no other keys. `count` is a JSON number, never a string.
- Query parameters are ignored (Non-goals: no filtering, no paging). A request body, if any, is ignored.

### `PATCH /todos/count`, `DELETE /todos/count`

Unchanged id routes: `404`, body `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`. For `PATCH`, 002's body rules run first, so the test sends a valid body (`{"done": true}`) as the spec says (AC-900.2).

### Everything else

`GET /todos`, `POST /todos`, `PATCH /todos/{id}`, `DELETE /todos/{id}`, the probes and the error format are unchanged (AC-900.2).

### Test harness

No new fixtures. The acceptance tests go in a new file (e.g. `tests/test_todos_count.py`) and reuse `tests/conftest.py`'s `client`. The autouse `_fresh_database` fixture drops the table per test, so each test starts with no todos (AC-900.2); the AC-900.1 test creates its three todos with `POST /todos`. `tests/test_todos_api.py` and `tests/test_todos_title_patch.py` are not modified.

## Data

No change. No migration, no index.
