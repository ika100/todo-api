# Design — 900 Count the todos with GET /todos/count

Builds on the designs of [001](../001-todo-rest-api-list-create-mark-done-not/design.md) and [002](../002-change-a-todo-s-title-through-patch/design.md). Everything there stays valid. The only changes are the ones listed here.

## Decisions

- **One new route, `GET /todos/count`, on the existing `/todos` router.** No `GET /todos/{id}` route exists, so the new route cannot shadow or be shadowed by another GET route. It is still declared before the `/{todo_id}` routes, so that the order stays right if a `GET /todos/{id}` is ever added (AC-900.1, AC-900.2).
- **No `PATCH` or `DELETE` handler for `/todos/count`.** These requests keep matching `/todos/{todo_id}`. `parse_id("count")` returns `None`, so they answer `404 todo_not_found` without database access, exactly as for any non-UUID id. A `PATCH` with an invalid body still answers `422` first (rule order of 002, unchanged). The guard holds today and must stay true after the build (AC-900.3).
- **`SELECT count(*)` in the database.** The repository gets `count_todos(conn) -> int`. The handler does not load the list (that is the problem the spec solves). The query goes through `Database.run`, so the 2.5 s deadline and the `503 unavailable` mapping apply unchanged.
- **No migration, no config, no gitops change** (spec non-goals). No ADR: every decision is local to this feature.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `count_todos(conn) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler `count_todos` | changed |
| `README.md` | endpoint list gains `GET /todos/count`; link to spec 900 | changed |

```python
# todos/repository.py
async def count_todos(conn: AsyncConnection) -> int: ...  # SELECT count(*) FROM todos

# todos/router.py
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse: ...  # 200 {"count": n}
```

## Contract

### `GET /todos/count`

| Condition | Response | Criteria |
|---|---|---|
| database answers | `200`, `Content-Type: application/json`, body exactly `{"count": <int>}` (number of rows in `todos`, `>= 0`, a JSON integer, no other keys) | AC-900.1, AC-900.2 |
| database unreachable or slower than 2.5 s | `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` (unchanged mapping) | — |

- Query parameters are ignored (no filtering or paging; non-goal).
- Other methods on `/todos/count`: `PATCH` (valid body) and `DELETE` → `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, identical to any non-UUID id (AC-900.3). `POST /todos/count` and `PUT /todos/count` keep the framework's generic answers; they are not part of this spec.
- `GET`, `POST /todos`, `PATCH`/`DELETE /todos/{id}`, the probes, serialization and the error body format are unchanged (AC-900.3).

### Test harness

No new fixtures. The acceptance tests go in a new file (e.g. `tests/test_todos_count.py`) and reuse `tests/conftest.py` as it is (`client`). Create todos with `POST /todos`. Existing test files are not modified.

## Data

No change. No migration.
