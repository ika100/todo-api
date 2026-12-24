---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from one SELECT count(*); PATCH/DELETE /todos/count keep answering 404 todo_not_found'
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

Contract and decisions: [design.md](design.md). No ADR, no migration, no gitops change; `pyproject.toml`, the lock file, `Dockerfile`, CI and `docs/env-vars.md` do not change.

Levels: t1. One task, because the repository function and the route are a few lines each and the acceptance tests can only pass once both exist. The acceptance tests are written by the testers in a new file using the existing `tests/conftest.py` harness; no task edits them, `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` with one count query, and the PATCH/DELETE id routes stay exactly as they are.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` and returning the integer (`fetchone()`; a missing row is a `RuntimeError`, like `create_todo`). Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` returning `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`. Register `GET` only; do not add PATCH/DELETE handlers for `/count` and do not change `patch_todo`, `delete_todo` or `parse_id` (AC-900.3 relies on the existing `/{todo_id}` routes answering `404 todo_not_found`).
- `README.md`: add `` - `GET /todos/count` count todos (`{"count": n}`) `` after the `GET /todos` line.

**Done when:** the AC-900.1, AC-900.2 and AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
