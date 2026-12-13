---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from one SELECT count(*); PATCH/DELETE /todos/count stay the existing todo_not_found 404'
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
**Goal:** Return how many todos exist with one aggregate query, without touching the existing routes. The contract is in `design.md`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` and returning the scalar as an `int` (0 when the table is empty).
- `router.py`: add `@router.get("/count")` with `async def count_todos(request: Request) -> JSONResponse`, calling `await request.app.state.db.run(repository.count_todos)` and returning `JSONResponse({"count": n})` (status 200, `application/json`).
- Register only `GET`. Do not add PATCH/DELETE handlers for `/count` and do not special-case `"count"` in `patch_todo`/`delete_todo`: those requests already reach `/{todo_id}`, where `parse_id` returns `None`, giving the `todo_not_found` 404 (AC-900.3).
- No change to `to_json`, the other handlers, `errors.py`, the schema or the config.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run quality` and `devbox run test` are green.
