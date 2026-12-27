---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'Add GET /todos/count returning {"count": n} from one SELECT count(*), leaving PATCH/DELETE /todos/count on the existing 404 todo_not_found path'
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

Contract and decisions: [design.md](design.md). There is no ADR: every decision is local to this feature.

Levels: t1. One task, because the route imports the query and neither is testable through the API alone. The acceptance tests for this spec are written by the testers in a new file before coding, using the existing `tests/conftest.py` harness; no task edits them, `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`. No migration, no new package, no change to `pyproject.toml`, `Dockerfile`, CI, `docs/env-vars.md` or the gitops entry.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` as `application/json`, counted in the database, while `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` through the unchanged id handlers.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running the constant statement `SELECT count(*) FROM todos` (no parameters, bandit clean) and returning an `int`. Do not change `SCHEMA_SQL` or the other queries.
- `router.py`: add `@router.get("/count")` with handler `count_todos(request: Request) -> JSONResponse` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`. Do not load the list.
- Do not add `PATCH`, `DELETE` or any other method on `/count`, and do not special-case `"count"` in `parse_id` or the id handlers: AC-900.3 relies on `/todos/{todo_id}` answering them unchanged (design, Decisions).
- Leave `list_todos`, `create_todo`, `patch_todo`, `delete_todo`, `to_json` and `_not_found` unchanged.
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` after the `GET /todos` line.

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and the unchanged spec 001 and 002 acceptance tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
