---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'Add GET /todos/count returning {"count": n} from one SELECT count(*), leaving PATCH/DELETE /todos/{id} unchanged'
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

Design and contract: [design.md](design.md). No ADR, no migration, no new package, no gitops change. The acceptance tests are written by the testers in a new file before coding, using the existing `tests/conftest.py` harness; no task edits them, `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`.

One task: the repository function and the route that calls it are one change, since the route cannot pass its checks without the function, and splitting them would only serialize two small edits.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** `GET /todos/count` answers `200 {"count": n}` with `application/json`; `PATCH`/`DELETE /todos/count` keep answering `404 todo_not_found` and the other endpoints do not change.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; fetch one row and return `int(row[0])` (raise `RuntimeError` if no row, like `create_todo`). No parameters, no change to `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count")` handler `count_todos(request)` that returns `JSONResponse({"count": await request.app.state.db.run(repository.count_todos)})`. Register `GET` only (no `api_route`, no other methods on `/count`), so `PATCH`/`DELETE /todos/count` still reach `/{todo_id}` and answer `404 todo_not_found` (design, Decisions).
- Do not touch `patch_todo`, `delete_todo`, `list_todos`, `create_todo`, `validation.py` or `errors.py`.
- `README.md`: after the `GET /todos` line add "- `GET /todos/count` count todos (`{"count": n}`)", and add `[spec 900](docs/specs/900-count-todos-with-get-todos-count/spec.md)` to the "Details:" line next to the spec 002 and 001 links.

**Done when:** the AC-900.1 to AC-900.3 acceptance tests and all existing tests pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
