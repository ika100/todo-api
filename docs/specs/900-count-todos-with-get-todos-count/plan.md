---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'GET /todos/count returns {"count": n} from one SELECT count(*), without shadowing the id routes'
tasks:
- id: t1
  title: Add repository.count_todos and the GET /todos/count route
  files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md]
  covers: [AC-900.1, AC-900.2]
  parallel_safe: true
  depends_on: []
  done: true
---

# Plan — 900 Count the todos with GET /todos/count

Design and contract: [design.md](design.md). There is no ADR, because every decision is local to this feature.

Levels: t1. There is one task: the query and the route are about ten lines in total, and splitting them would only make t2 wait for t1. Before coding, the testers write the acceptance tests in a new file using the existing `tests/conftest.py` harness. No task edits them. There is no migration, and `pyproject.toml`, `Dockerfile`, CI, `docs/env-vars.md` and the gitops entry do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2
**Goal:** `GET /todos/count` answers `200 {"count": n}` as JSON. `PATCH` and `DELETE` on `/todos/count` keep answering `404 todo_not_found`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` that runs `SELECT count(*) FROM todos` and returns the integer (`fetchone()`, then raise `RuntimeError` if the row is `None`, like `create_todo`). Leave `SCHEMA_SQL` unchanged.
- `router.py`: add `@router.get("/count") async def count_todos(request: Request) -> JSONResponse` returning `JSONResponse({"count": n})` with `n = await request.app.state.db.run(repository.count_todos)`. Declare it after `list_todos`/`create_todo` and before `patch_todo`.
- Register only GET on `/count`. Do not add special cases for `"count"` in `patch_todo`/`delete_todo`, because the existing `parse_id` → 404 path already covers them.
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` after the `GET /todos` line, and a link to spec 900 next to the existing spec links.

**Done when:** the AC-900.1 and AC-900.2 acceptance tests and all existing tests (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
