---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos; the id routes keep answering todo_not_found for count"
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
**Goal:** answer `GET /todos/count` with `200 {"count": n}` per the contract in `design.md`, without changing how `PATCH`/`DELETE /todos/{id}` treat the path segment `count`.

**Implementation notes:**
- `repository.py`: `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: `@router.get("/count")` → `count = await request.app.state.db.run(repository.count_todos)`; `return JSONResponse({"count": count})`.
- Register it with `@router.get` only; do not add other methods for `/count`, so `PATCH`/`DELETE /todos/count` still reach the `/{todo_id}` handlers and answer `todo_not_found` (AC-900.3).
- No change to `list_todos`, `create_todo`, `patch_todo`, `delete_todo` or the error handlers.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, along with the existing suite, and `devbox run quality` is green.
