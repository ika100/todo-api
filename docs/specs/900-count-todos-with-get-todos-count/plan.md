---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*) on the todos table'
tasks:
  - id: t1
    title: Add count_todos query and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count_todos query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2
**Goal:** Callers get the number of todos from `GET /todos/count` as `200 {"count": n}` without downloading the list, and the existing endpoints, including `PATCH`/`DELETE /todos/count` returning `404 todo_not_found`, keep working exactly as they do today. The contract is in [design.md](design.md).

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` that runs `SELECT count(*) FROM todos` and returns the value as `int`.
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that calls `await request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`.
- Do not change the `/{todo_id}` PATCH/DELETE handlers: `parse_id("count")` already returns `None`, so they answer `404 todo_not_found` (AC-900.2).
- Add no new error handling: `db.run` already maps an unreachable database to `503 unavailable`.
- Keep the module docstrings accurate. No config, schema or gitops change.

**Done when:** the AC-900.1 and AC-900.2 acceptance tests pass, the existing `tests/` suite still passes, and `devbox run ci` is green.
