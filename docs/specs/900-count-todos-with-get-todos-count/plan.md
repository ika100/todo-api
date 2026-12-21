---
spec_id: 900-count-todos-with-get-todos-count
shape: service-python
spec_hash: 363b4048d584
summary: 'GET /todos/count returns {"count": n} from a SELECT count(*); PATCH/DELETE on /todos/count stay 404 todo_not_found'
tasks:
  - id: t1
    title: Add count_todos query and the GET /todos/count route
    files: [src/todo_api/todos/repository.py, src/todo_api/todos/router.py]
    covers: [AC-900.1, AC-900.2, AC-900.3]
    parallel_safe: true
    depends_on: []
    done: true
---

## t1 — Add count_todos query and the GET /todos/count route

**Files:** src/todo_api/todos/repository.py, src/todo_api/todos/router.py
**Covers:** AC-900.1, AC-900.2, AC-900.3
**Goal:** Add `GET /todos/count`, which answers `200 {"count": <int>}` as `application/json` with the number of todos. It reads the number with one `SELECT count(*)` through `Database.run`, so the deadline, lazy schema creation and `503 unavailable` mapping behave as they do for `GET /todos`. The existing routes, including `PATCH`/`DELETE` on `/todos/count`, stay unchanged (see design.md, Contract).

**Implementation notes:**
- `repository.py`: `async def count_todos(conn: AsyncConnection) -> int` runs `SELECT count(*) FROM todos` and returns `int(row[0])`. It is a fixed, parameterless query.
- `router.py`: `@router.get("/count")` handler that returns `JSONResponse({"count": n})`. Register it above the `/{todo_id}` routes so the file reads in match order.
- Register only `GET`. `PATCH`/`DELETE /todos/count` must keep reaching the existing `/{todo_id}` handlers, where `parse_id("count")` is `None` and the answer is `404 todo_not_found` (AC-900.3). Do not touch those handlers or `validation.py`.
- Keep mypy strict clean: `fetchone()` is `Optional`. If it is `None`, raise `RuntimeError`, as `create_todo` does.

**Done when:** the acceptance tests for AC-900.1, AC-900.2 and AC-900.3 pass, the existing tests in `tests/` still pass, and `devbox run quality` is green.
