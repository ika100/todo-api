---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'GET /todos/count returns {"count": n} computed with SELECT count(*)'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2]
    parallel_safe: true
    depends_on: []
    done: true
---

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2
**Goal:** Return the number of stored todos at `GET /todos/count` as `{"count": n}` without loading the rows, leaving every existing route unchanged (contract in design.md).

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the single integer (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` that calls `await request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Do not touch the `PATCH`/`DELETE` `/{todo_id}` handlers: `parse_id("count")` already yields `None` and answers `todo_not_found`.
- One query, one handler; no new modules, config or dependencies.

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the existing test suite still passes, and `devbox run quality` is green.
