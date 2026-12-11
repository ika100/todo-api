---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns the number of todos as {"count": n}'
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
**Goal:** Callers get the number of todos from `GET /todos/count` as `{"count": n}` without downloading the list, while `PATCH`/`DELETE /todos/count` keep answering the existing `todo_not_found` 404. Contract: `design.md`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (fetchone()[0]; raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count")` handler `count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only `GET` on `/count`; do not add PATCH/DELETE handlers for it, so those requests keep falling through to `/{todo_id}` and get `todo_not_found` (AC-900.3).
- Do not change any existing handler, the schema or the error module.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run quality` and `devbox run test` are green.
