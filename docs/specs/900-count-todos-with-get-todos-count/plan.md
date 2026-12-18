---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'Add GET /todos/count returning {"count": n} from one SELECT count(*); the id routes keep answering 404 for "count"'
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

Levels: t1. The acceptance tests are written by the testers in a new file before coding, using the existing `tests/conftest.py` harness. No task edits them, `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`. There is no migration, no new dependency, and `pyproject.toml`, `Dockerfile`, CI, `docs/env-vars.md` and the gitops entry do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` from one count query, and the existing routes, including `PATCH`/`DELETE /todos/count` → `404 todo_not_found`, do not change.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` that runs `SELECT count(*) FROM todos` and returns the integer (a `None` row raises `RuntimeError`, like `create_todo`). Do not change `SCHEMA_SQL` or the other queries.
- `router.py`: add `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` returning `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`. GET only: do not register `PATCH`/`DELETE` on `/count` and do not add special cases to `patch_todo` or `delete_todo`. Their `parse_id` already answers `404 todo_not_found` for `count` (design, Decisions).
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` after the `GET /todos` line.

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
