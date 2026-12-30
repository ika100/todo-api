---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: GET /todos/count returns the number of todos
tasks:
  - id: t1
    title: Add GET /todos/count
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add GET /todos/count

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, tests/unit/test_db_internals.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Add the count query and its route as in [design.md](design.md), leaving every existing route as it is.

**Implementation notes:**
- `repository.count_todos(conn) -> int`: run `SELECT count(*) FROM todos` and return the first column. `fetchone()` is typed as optional, so raise `RuntimeError` on `None`, as `create_todo` does.
- `router.count_todos`: `@router.get("/count")`, directly after `list_todos`; pass `repository.count_todos` to `request.app.state.db.run` and return `JSONResponse({"count": count})`.
- Do not touch `patch_todo`, `delete_todo` or `parse_id`; AC-900.3 holds because the new route is GET only.
- `tests/unit/test_db_internals.py`: one test for the `RuntimeError` branch, in the style of `test_create_todo_without_row_raises`.
- `README.md`: add `GET /todos/count` to the API list and link spec 900 under "Details".

**Done when:** the acceptance tests for AC-900.1 to AC-900.3 pass, the existing tests pass unchanged, and `devbox run quality` is green.
