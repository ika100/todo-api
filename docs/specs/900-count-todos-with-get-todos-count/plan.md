---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: Add GET /todos/count (SELECT count(*) through Database.run) and keep PATCH/DELETE /todos/count on the todo_not_found path
tasks:
  - id: t1
    title: Add repository.count_todos and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

Design and contract: [design.md](design.md). There is no ADR: every decision is local to this feature.

Levels: t1. One task, because the repository function and the route that makes its acceptance tests pass are one change of a few lines. The acceptance tests are written by the testers in a new file before coding, using the existing `tests/conftest.py`. No task edits them or any existing test file. There is no migration, and `pyproject.toml`, `Dockerfile`, CI, config and gitops do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` from one `SELECT count(*)`, and `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` and returning the integer (raise `RuntimeError` if no row, like `create_todo`). No bound parameters are needed. Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count")` handler `count_todos(request)` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`. Declare it before the `/{todo_id}` routes.
- Do not add `PATCH` or `DELETE` handlers for `/count` and do not special-case `"count"` in `parse_id` or the existing handlers (AC-900.3 relies on the existing path).
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` after the `GET /todos` line, and a link to spec 900 next to the spec 002 link.

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
