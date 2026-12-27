---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: "GET /todos/count returns the number of todos as a count object"
tasks:
  - id: t1
    title: Add count_todos query and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

# Plan — 900 Count the todos with GET /todos/count

Design: [design.md](design.md).

## t1 — Add count_todos query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Expose the number of todos at `GET /todos/count` as `{"count": n}`, computed in the database, without changing any existing route.

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return the single integer (raise `RuntimeError` if no row, as `create_todo` does).
- `router.py`: add `@router.get("/count")` returning `JSONResponse({"count": n})`, with `n = await request.app.state.db.run(repository.count_todos)`. Place it before the `/{todo_id}` routes.
- Register no `PATCH`/`DELETE` on `/count`; the existing id handlers already answer `404 todo_not_found` for it (AC-900.3). Do not touch `patch_todo`, `delete_todo`, `list_todos` or `create_todo`.
- Keep `devbox run quality` green (mypy: return type `int`).

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass (AC-900.3 is a guard and passes before the change too), and `devbox run ci` is green.
