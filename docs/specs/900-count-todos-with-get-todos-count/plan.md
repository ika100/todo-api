---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the todo count from a SELECT count(*), leaving the id routes unchanged"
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
**Goal:** Expose the number of stored todos as `GET /todos/count` → `200 {"count": n}` per the contract in design.md, computed in the database, without touching the PATCH/DELETE id routes.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the single value as `int` (0 for an empty table; raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count")` handler `count_todos(request)` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only `GET` on `/count`; do not add PATCH/DELETE handlers or special-case `"count"` in the id routes. `parse_id("count")` already yields `None` → existing `_not_found()` (AC-900.3).
- No schema, config or dependency change.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run ci` is green (the AC-900.3 guard tests pass before and after this task).
