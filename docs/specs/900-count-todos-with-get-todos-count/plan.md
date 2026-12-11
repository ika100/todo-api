---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*); PATCH/DELETE /todos/count stay 404 todo_not_found'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Answer `GET /todos/count` with `200 {"count": n}` per the contract in design.md, without changing any existing route.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the value as `int` (0 when empty).
- `router.py`: add `@router.get("/count")` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Do not touch `patch_todo`, `delete_todo` or `validation.py`: PATCH/DELETE `/todos/count` already reach `/{todo_id}`, where `parse_id("count")` yields `404 todo_not_found` (AC-900.3).
- Keep `mypy` and `ruff` clean (`devbox run quality`).

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run ci` is green (existing tests unchanged).
