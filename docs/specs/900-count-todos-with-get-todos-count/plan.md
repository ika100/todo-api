---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*) on the todos table'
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
**Goal:** Callers get the number of todos from `GET /todos/count` as `{"count": n}` without downloading the list, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` through the existing id routes. Contract: `design.md`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the scalar as `int` (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add `@router.get("/count")` calling `request.app.state.db.run(repository.count_todos)` and returning `JSONResponse({"count": n})`.
- Do not touch the `PATCH /{todo_id}` and `DELETE /{todo_id}` handlers; `parse_id("count")` already yields `None` → `404 todo_not_found` (AC-900.3 is a guard).
- No unit test file: the query needs Postgres, and the acceptance tests run against the real database via the existing fixtures.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing `tests/` suite still passes, and `devbox run quality` is green.
