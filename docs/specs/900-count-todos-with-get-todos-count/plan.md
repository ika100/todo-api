---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} computed with SELECT count(*)'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Expose the number of todos at `GET /todos/count` as `{"count": n}` per the contract in design.md, computed in the database, without changing any existing route.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (guard a `None` row like `create_todo` does).
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only `GET` on `/count`; do not add PATCH/DELETE handlers or a `GET /{todo_id}`. PATCH/DELETE on `/todos/count` must keep falling through to `/{todo_id}` and answer `404 todo_not_found` (AC-900.3).
- One task because the route needs the query; the change is small and the AC-900.1/.2 tests can only pass with both.

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the AC-900.3 guard tests and the existing suite (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) still pass, and `devbox run quality` is green.
