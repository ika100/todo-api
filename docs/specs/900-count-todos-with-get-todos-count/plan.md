---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos from one SELECT count(*); PATCH and DELETE on it stay 404 todo_not_found"
tasks:
  - id: t1
    title: Add count_todos query and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count_todos query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** expose the number of todos at `GET /todos/count` as `{"count": n}` per the contract in design.md, without loading the rows and without changing any existing route.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return `int` of the single column (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only `GET` on `/count`; adding `PATCH`/`DELETE` there would turn AC-900.3's `404` into `405`.
- Do not touch `patch_todo`, `delete_todo`, `parse_id` or the error model: `"count"` already fails `parse_id` and yields `404 todo_not_found` (AC-900.3 is a guard and passes before and after).
- The acceptance tests exercise both new functions end to end against the database, so no extra unit test file is planned.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run ci` is green.
