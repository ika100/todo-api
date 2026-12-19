---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*), with the id routes unchanged'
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
**Goal:** Return the number of todos as `{"count": n}` from one `SELECT count(*)`, without loading the list, and leave every existing route as it is. The contract is in `design.md`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` that runs `SELECT count(*) FROM todos` and returns `int(row[0])`. If `fetchone()` returns `None`, raise `RuntimeError`, as `create_todo` does.
- `router.py`: add `@router.get("/count")` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`. Put it next to `list_todos`.
- Do not add `PATCH`/`DELETE` handlers for `/count` and do not change `patch_todo`/`delete_todo`: `parse_id("count")` returns `None`, so they already answer `404 todo_not_found` (AC-900.3).
- No schema, config, dependency or gitops change.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass (AC-900.3 passes before and after the change), the existing `tests/` suite still passes, and `devbox run quality` is green.
