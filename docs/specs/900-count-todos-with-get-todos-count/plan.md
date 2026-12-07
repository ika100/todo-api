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
**Goal:** expose the number of todos as `GET /todos/count` → `200 {"count": n}` per the contract in design.md, without changing any existing route.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the integer (0 when the table is empty).
- `router.py`: add `@router.get("/count")` returning `JSONResponse({"count": n})`, with `n = await request.app.state.db.run(repository.count_todos)`, in the style of `list_todos`.
- Register it with `GET` only; leave `patch_todo` and `delete_todo` untouched, so `PATCH`/`DELETE /todos/count` keep answering the `todo_not_found` 404 via `parse_id` (AC-900.3).
- No new dependency, configuration, schema or gitops change (spec non-goals).

**Done when:** the acceptance tests for AC-900.1 and AC-900.2 pass, the AC-900.3 guard tests still pass, the existing suites (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) stay green, and `devbox run quality` passes.
