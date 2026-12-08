---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'Add GET /todos/count returning {"count": n} from a database count(*); PATCH/DELETE on /todos/count keep answering 404 todo_not_found'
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

Levels: t1. One task, because the query and the route that makes its acceptance tests pass are one change. The acceptance tests are written by the testers in a new file before coding, using the existing `tests/conftest.py` harness; no task edits them, nor `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`. There is no migration, and `pyproject.toml`, `Dockerfile`, CI, `docs/env-vars.md` and the gitops repo do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` with `application/json`, counted in the database; every other route behaves exactly as before.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` (no parameters), `fetchone()`, return `int(row[0])`; raise `RuntimeError` if no row, like `create_todo`. Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` that returns `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`.
- Do not add any code for `PATCH`/`DELETE /todos/count`: they already reach `/{todo_id}`, where `parse_id("count")` is `None` and `404 todo_not_found` is raised (AC-900.3, a guard that passes before the build). Do not change `patch_todo`, `delete_todo`, `parse_id` or the error handlers.
- `README.md`: add the line ``- `GET /todos/count` count the todos (`{"count": n}`)`` after the `GET /todos` line, and a link to spec 900 next to the spec 002 link.

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
