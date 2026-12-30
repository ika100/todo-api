---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: Add GET /todos/count, which returns the number of stored todos from one SQL count
tasks:
  - id: t1
    title: Add count_todos and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

Contract and decisions: [design.md](design.md). One task, because the query and its route are only useful together. No new packages, configuration, migration or gitops change.

## t1 — Add count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": <n>}` from a single `SELECT count(*)`, and every existing route behaves as before.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` after `list_todos`. Run `SELECT count(*) FROM todos` with `conn.execute`, fetch one row and return its first column as `int`. If the row is `None`, raise `RuntimeError`, as `create_todo` does.
- `router.py`: add `@router.get("/count")` with `async def count_todos(request: Request) -> JSONResponse` after `list_todos`. It calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": count})`.
- Do not touch the `/{todo_id}` routes, `parse_id` or the error handlers: `PATCH` and `DELETE /todos/count` already answer `404 todo_not_found` (see design).
- `tests/unit/test_db_internals.py`: add unit tests with a mocked connection for `count_todos`: it returns the number of the row, and it raises `RuntimeError` without a row.
- `README.md`: add `` - `GET /todos/count` count the todos (`{"count": 3}`) `` to the API list after `GET /todos`, and add spec 900 to the "Details" links.

**Done when:** the acceptance tests for AC-900.1 to AC-900.3 and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run bandit` pass.
