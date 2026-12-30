---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: GET /todos/count returns the number of todos, counted by Postgres
tasks:
  - id: t1
    title: Add the count query and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

One task: the route and its query are useless apart and touch a few lines each.

## t1 — Add the count query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` as in [design.md](design.md), and every existing endpoint behaves as before.

**Implementation notes:**
- `repository.py`: add `count_todos(conn: AsyncConnection) -> int` after `list_todos`, running `SELECT count(*) FROM todos`. `fetchone()` is typed as optional, so raise `RuntimeError` on `None`, as `create_todo` does.
- `router.py`: add `@router.get("/count")` directly after `list_todos`, before the `/{todo_id}` routes. Call `request.app.state.db.run(repository.count_todos)` and return `JSONResponse({"count": count})`.
- Leave the `PATCH` and `DELETE` handlers and `validation.py` alone; AC-900.3 already holds through `parse_id`.
- `tests/unit/test_db_internals.py`: add a unit test for the `None` row, following `test_create_todo_without_row_raises`.
- `README.md`: add `GET /todos/count` to the API list, and spec 900 to its "Details" links.

**Done when:** the acceptance tests for AC-900.1 to AC-900.3 pass, the existing tests pass unchanged, and `devbox run quality` is green.
