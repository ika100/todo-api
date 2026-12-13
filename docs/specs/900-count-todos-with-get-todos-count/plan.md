---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos; PATCH/DELETE /todos/count keep answering todo_not_found"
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
**Goal:** Expose the number of todos at `GET /todos/count` as `{"count": n}` per the contract in `design.md`, without changing how `PATCH`/`DELETE /todos/count` are answered.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return `int(row[0])` (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that returns `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`. Name the handler so it does not shadow the imported `repository` module.
- Add only the `GET` route. Do not add `PATCH`/`DELETE` handlers or a 405 for `/count`: those requests must keep falling through to `/{todo_id}` and get `todo_not_found` (AC-900.3).
- Keep docstrings and typing consistent with the module; `devbox run quality` must pass.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing tests in `tests/` still pass, and `devbox run ci` is green.
