---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos from a SELECT count(*); the id routes stay unchanged"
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
**Goal:** expose the number of todos at `GET /todos/count` as `{"count": n}` per the contract in design.md, without touching the existing endpoints.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` (parameterless, no f-strings); return the int.
- `router.py`: add `@router.get("/count")` returning `JSONResponse({"count": <int>})` via `request.app.state.db.run(repository.count_todos)`; give the handler a name that does not shadow the repository function (e.g. `count_todos_route`).
- Do not modify `patch_todo` / `delete_todo`: `PATCH`/`DELETE /todos/count` must keep falling through to `/{todo_id}` and answer `todo_not_found` (AC-900.3).
- A database outage surfaces as the existing `DatabaseUnavailable` -> 503; no new error handling.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run quality` and `devbox run test` are green.
