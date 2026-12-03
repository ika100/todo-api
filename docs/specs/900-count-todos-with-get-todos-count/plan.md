---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: GET /todos/count returns the number of todos, computed with SELECT count(*)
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
**Goal:** Callers get the number of todos from `GET /todos/count` as `200 {"count": n}` without the list being loaded, per the contract in design.md; the id routes and all existing endpoints keep their behaviour.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return a Python `int`.
- `router.py`: add `@router.get("/count")` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`, so a database outage maps to the existing `503 unavailable`.
- Do not touch the `PATCH`/`DELETE /{todo_id}` handlers: `parse_id("count")` already returns `None`, so they answer `todo_not_found` (AC-900.2).

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the existing test suite stays green, and `devbox run quality` passes.
