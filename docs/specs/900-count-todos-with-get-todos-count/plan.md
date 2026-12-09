---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SQL count, leaving PATCH/DELETE /todos/count on the id routes'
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

## t1 — Add count_todos query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** a caller gets the number of todos from `GET /todos/count` as `{"count": n}` without the list being loaded, while `PATCH`/`DELETE /todos/count` keep answering the existing `404 todo_not_found` (see design.md, Contract).

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos` and returning the integer (raise `RuntimeError` if no row, like `create_todo`).
- `router.py`: add a GET-only `@router.get("/count")` handler that runs `repository.count_todos` through `request.app.state.db.run` and returns `JSONResponse({"count": n})`. Declare it before the `/{todo_id}` routes.
- Do not register PATCH, DELETE or `api_route` handlers on `/count`; the existing id handlers must keep producing `404 todo_not_found` for it (AC-900.3).
- No change to other endpoints, errors, config or schema.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run ci` is green (ruff, mypy, coverage of the new handler and query through the acceptance tests).
