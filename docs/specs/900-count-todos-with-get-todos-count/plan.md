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
**Goal:** Callers get the number of todos from `GET /todos/count` as `200 {"count": n}` without the list being loaded, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` like any unknown id. Contract: `design.md` § Contract.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return a Python `int` (0 for an empty table).
- `router.py`: add `@router.get("/count")` calling `request.app.state.db.run(repository.count_todos)` and returning `JSONResponse({"count": n})`, so database errors flow through the existing `DatabaseUnavailable` → `503` handling.
- Do not touch the `/{todo_id}` routes or `validation.py`: the guard (AC-900.3) already holds because `parse_id("count")` returns `None`; adding the `GET` route must not turn `PATCH`/`DELETE /todos/count` into `405` (Starlette prefers the full method match of `/{todo_id}`).
- No schema, config or dependency change.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing tests in `tests/` still pass, and `devbox run quality` is green.
