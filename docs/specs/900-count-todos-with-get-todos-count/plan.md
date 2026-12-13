---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos; PATCH and DELETE on /todos/count stay 404 todo_not_found"
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Add a repository function that counts the rows in `todos`, and a `GET /todos/count` route that returns `{"count": n}` as JSON. Follow the contract in `design.md`. The existing `PATCH` and `DELETE /{todo_id}` routes stay unchanged, so `/todos/count` still answers 404 `todo_not_found` for those methods.

**Implementation notes:**
- `repository.py`: `async def count_todos(conn: AsyncConnection) -> int` runs `SELECT count(*) FROM todos`, reads the row with `fetchone()` and returns `int(row[0])`. Raise `RuntimeError` if no row comes back, as `create_todo` does.
- `router.py`: `@router.get("/count")` calls `await request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})`. Name the handler something like `count_todos_route` so it does not shadow the repository import.
- Do not touch `patch_todo` or `delete_todo`. `parse_id("count")` already returns `None`, which gives 404 (AC-900.3).
- No new dependency, configuration or schema change.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, along with the existing `tests/test_todos_api.py` and `tests/test_todos_title_patch.py`, and `devbox run quality` is green.
