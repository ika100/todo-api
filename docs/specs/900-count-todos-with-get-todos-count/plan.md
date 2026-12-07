---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'GET /todos/count returns {"count": n} from a SQL count, without shadowing the id routes'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md]
    covers: [AC-900.1, AC-900.2]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

See [design.md](design.md) for the contract.

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2
**Goal:** `GET /todos/count` answers `200 {"count": n}` with `Content-Type: application/json`, where `n` is the number of todos, counted in the database. `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` through the existing id routes.

**Implementation notes:**
- `repository.py`: `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer from `fetchone()` (raise `RuntimeError` on no row, as `create_todo` does).
- `router.py`: `@router.get("/count")` handler that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`. Declare it after `list_todos`/`create_todo` and before the `/{todo_id}` routes.
- Register `GET` only; add no other method on `/count`, so `PATCH`/`DELETE /todos/count` fall through to the id handlers (`parse_id("count")` gives `None` → `404 todo_not_found`).
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` to the endpoint list after `GET /todos`.
- Do not change the existing handlers, error module or schema.

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the existing tests (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) still pass, and `devbox run ci` is green.
