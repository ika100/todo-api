---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos, counted with SELECT count(*)"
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
**Goal:** expose the number of todos at `GET /todos/count` as `{"count": n}` without loading the rows, leaving every existing route unchanged (see design.md contract).

**Implementation notes:**
- `repository.py`: `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` returning `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`.
- Do not touch `patch_todo`/`delete_todo`: `parse_id("count")` already yields the `todo_not_found` 404 (AC-900.3 is a guard).

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass and `devbox run quality` is green.
