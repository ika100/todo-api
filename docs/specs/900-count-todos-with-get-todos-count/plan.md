---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 44aaaeaf0c84
summary: 'Add GET /todos/count returning {"count": n} from one SELECT count(*), without shadowing PATCH/DELETE /todos/{id}'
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

Design and contract: [design.md](design.md). There is no ADR and no gitops task: the spec rules out gitops, configuration and schema changes.

Levels: t1. This is one task because the repository function and the route are a few lines each, and the route cannot pass its acceptance tests without the query. The testers write the AC-900 acceptance tests in a new file before coding, using the existing `tests/conftest.py` harness. No task edits them, `tests/test_todos_api.py` or `tests/test_todos_title_patch.py`. `pyproject.toml`, `Dockerfile`, CI and `docs/env-vars.md` do not change.

## t1 — Add repository.count_todos and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2
**Goal:** `GET /todos/count` answers `200 {"count": n}` as JSON. `PATCH` and `DELETE` on `/todos/count` still answer `404 todo_not_found`, and every existing endpoint behaves as before.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` that runs `SELECT count(*) FROM todos` and returns the integer. If `fetchone()` returns `None`, raise `RuntimeError`, as `create_todo` does. Do not change `SCHEMA_SQL`.
- `router.py`: add `@router.get("/count")` `async def count_todos(request: Request) -> JSONResponse` with `n = await request.app.state.db.run(repository.count_todos)` and `return JSONResponse({"count": n})`. Declare it after `create_todo` and before `patch_todo`.
- Add no `count` special case to `patch_todo` or `delete_todo`. `parse_id("count")` already returns `None`, which gives `404 todo_not_found`.
- `README.md`: add `` - `GET /todos/count` number of todos (`{"count": n}`) `` after the `GET /todos` line, and link spec 900 next to the existing spec links if there are any.

**Done when:** the AC-900.1 and AC-900.2 acceptance tests and every existing test pass with `devbox run test`, and `devbox run quality` and `devbox run security` pass.
