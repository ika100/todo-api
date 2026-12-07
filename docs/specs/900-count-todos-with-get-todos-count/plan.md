---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*), without shadowing the id routes'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2
**Goal:** Callers get the number of todos from `GET /todos/count` as `{"count": n}` with one database round trip, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` (contract in design.md).

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` executing `SELECT count(*) FROM todos`; return the integer (`count(*)` always yields one row; raise `RuntimeError` like `create_todo` if `fetchone()` returns None, to satisfy mypy).
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Register only GET on `/count`; do not touch the `patch_todo`/`delete_todo` handlers or `parse_id`: Starlette falls through to `/{todo_id}` for other methods, which already 404 on the non-UUID `count`.
- The API-level acceptance tests exercise the query against the real test database; no separate unit test file is needed (the repo has no repository unit tests).

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the existing test suite passes unchanged, and `devbox run quality` is green.
