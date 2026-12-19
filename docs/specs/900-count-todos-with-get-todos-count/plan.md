---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} computed with SELECT count(*); PATCH/DELETE /todos/count stay 404 todo_not_found'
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
**Goal:** Expose the number of todos at `GET /todos/count` as `{"count": n}` per the contract in design.md, computed in the database, without changing how `PATCH`/`DELETE /todos/count` or any existing endpoint answers.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` executing `SELECT count(*) FROM todos` and returning the integer (fetchone; treat a missing row as an error like `create_todo` does).
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` returning `JSONResponse({"count": n})` with `n = await request.app.state.db.run(repository.count_todos)`; going through `db.run` keeps the existing 503 `unavailable` behaviour.
- Add only a `GET` handler on `/count`. Do not add `PATCH`/`DELETE` handlers or `api_route` on `/count`: the existing `/{todo_id}` handlers must keep answering those with `404 todo_not_found` (AC-900.3).
- Keep the handler function name distinct from the imported module attribute if mypy/ruff complain (e.g. `get_todo_count`).

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing tests in `tests/` still pass, and `devbox run quality` is green.
