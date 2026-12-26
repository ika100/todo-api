---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "Add GET /todos/count returning the todo count from one SELECT count(*); the id routes stay unchanged"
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

Design and contract: [design.md](design.md). There is no ADR: every decision is local to this endpoint.

Levels: t1. The acceptance tests are written by the testers in a new file before coding, with the existing `tests/conftest.py` harness; no task edits them or `tests/test_todos_api.py`. There is no migration, no new dependency, and `pyproject.toml`, `Dockerfile`, CI and gitops do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` with `Content-Type: application/json`, computed by one `count(*)` query, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` through the existing id handlers.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; `fetchone()` and return `int(row[0])` (raise `RuntimeError` if no row, like `create_todo`). Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count")` handler `count_todos(request) -> JSONResponse` that runs `repository.count_todos` through `request.app.state.db.run` and returns `JSONResponse({"count": n})`, as in the design sketch.
- Do not touch `patch_todo` or `delete_todo`: `parse_id("count")` already returns `None`, which gives AC-900.3's `404 todo_not_found`.
- `README.md`: add `- GET /todos/count` count the todos (`{"count": n}`) after the `GET /todos` line, and add `[spec 900](docs/specs/900-count-todos-with-get-todos-count/spec.md)` to the "Details:" line next to the existing spec links.

**Done when:** the AC-900.1, AC-900.2 and AC-900.3 acceptance tests and the whole existing test suite pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass. AC-900.3 is a guard: its tests pass before and after this task.
