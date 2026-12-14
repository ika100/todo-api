---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*) on the todos table'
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
**Goal:** Answer `GET /todos/count` with `200 {"count": n}` per the contract in design.md, counting in the database, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` through the unchanged id routes.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` (no parameters) and returning the value as `int`.
- `router.py`: add `@router.get("/count")` handler that returns `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`; `JSONResponse` sets `Content-Type: application/json`.
- Do not touch `patch_todo`/`delete_todo`: `parse_id("count")` already yields `None` → `404 todo_not_found` (AC-900.3).
- Do not load the list and `len()` it; do not add query parameters (Non-goals).
- Database failures go through `Database.run` unchanged (503 `unavailable`).

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing `tests/test_todos_api.py` and `tests/test_todos_title_patch.py` still pass, and `devbox run quality` is green.
