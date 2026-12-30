---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: GET /todos/count returns the number of todos
tasks:
  - id: t1
    title: Add count query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Expose the number of stored todos at `GET /todos/count` as `{"count": n}`, per the contract in `design.md`, without touching the existing routes.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (0 when the table is empty).
- `router.py`: add `@router.get("/count")` handler `count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only `GET`; do not add `PATCH`/`DELETE` handlers for `/count`, so those keep falling through to `/{todo_id}` and answer `404 todo_not_found` (AC-900.3).
- Keep the module docstrings and existing handlers unchanged.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run quality` and `devbox run test` are green.
