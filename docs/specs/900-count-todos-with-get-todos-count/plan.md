---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*); id routes unchanged'
tasks:
  - id: t1
    title: Add count_todos query and GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

## t1 — Add count_todos query and GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py, README.md
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Callers get the number of todos from `GET /todos/count` as `{"count": n}` without downloading the list, while `PATCH`/`DELETE /todos/count` and every existing endpoint behave exactly as before. Contract in [design.md](design.md).

**Implementation notes:**
- `repository.py`: add `async def count_todos(conn: AsyncConnection) -> int` running `SELECT count(*) FROM todos`; return an `int`.
- `router.py`: add `@router.get("/count")` that calls `request.app.state.db.run(repository.count_todos)` and returns `JSONResponse({"count": n})` (status 200, `application/json`). A database outage maps to the existing 503 via `db.run`; add no handling of its own.
- Do not add `PATCH`/`DELETE` routes for `/count` and do not touch `patch_todo`/`delete_todo`: `parse_id("count")` already yields the `404 todo_not_found` that AC-900.3 guards.
- `README.md`: add `- \`GET /todos/count\` number of todos (\`{"count": n}\`)` to the endpoint list.
- No new package, env var, schema or gitops change.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, and `devbox run ci` is green (coverage of the new handler and query comes from those API tests).
