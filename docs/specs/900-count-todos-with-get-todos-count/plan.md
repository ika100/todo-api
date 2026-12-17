---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'Add GET /todos/count returning {"count": n} from one SELECT count(*), leaving the id routes unchanged'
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

Contract: [design.md](design.md). No ADR, no migration, no new package, no gitops change (non-goal). The acceptance tests are written by the testers in a new file before coding, using the existing `tests/conftest.py` harness; no task edits them or `tests/test_todos_api.py`.

One task: the repository function and the route that uses it only pass their checks together, and the whole change is two small edits.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` with one count query; `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found`.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` and returning the integer (raise `RuntimeError` if no row, like `create_todo`). Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` that returns `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`. Do not read the body.
- Register only `GET` on `/count`. Do not add `PATCH`/`DELETE` handlers for it and do not touch `patch_todo`, `delete_todo` or `parse_id`: their existing `404 todo_not_found` for a non-UUID id is AC-900.3.
- `README.md`: after the `GET /todos` line, add the line: GET /todos/count, number of todos as `{"count": n}` (same bullet style as the other endpoints).

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
