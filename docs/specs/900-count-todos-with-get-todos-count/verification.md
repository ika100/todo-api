# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 9039f6a · **Base:** 8447e73 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:51-54`, `src/todo_api/todos/repository.py:38-44` | Creates 3 todos; asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}`. Count is `SELECT count(*) FROM todos` as the design asks. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:51-54`, `src/todo_api/todos/repository.py:38-44` | Fresh DB (autouse `_fresh_database` drops the table, `tests/conftest.py:74-81`); asserts `200` and body `== {"count": 0}`, so it also covers the case where the table has not been created yet. |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_rejects_patch_and_delete` | `src/todo_api/todos/router.py:57-62`, `:73-77` (unchanged id handlers, `parse_id("count")` gives `None`, so `todo_not_found`) | Asserts `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` both give `404` with the exact `todo_not_found` body (message matches `src/todo_api/errors.py:16`), and the existing todo is still listed. The only router change is the new GET handler. No other handler changed, and `tests/test_todos_api.py` is untouched and green. |

## Non-goals

No filtering, paging or change to other endpoints. No gitops, config or schema change: the diff touches only `repository.py` (new function) and `router.py` (new GET route). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped filelock 4.2.4 -> 4.3.0 to fix CVEs so that `devbox run ci` (security gate) passes. Acceptable. Note: the lockfile header `revision` also went from 5 to 3. This is harmless, but it suggests the lock was rewritten by an older uv, so check it in the PR.
- t1 is `done: true`. Its files match the plan. ✔

## Contract

Matches `design.md`: GET-only `@router.get("/count")`, declared before `/{todo_id}` routes, returns `JSONResponse({"count": n})` via `request.app.state.db.run`. `count_todos` raises `RuntimeError` on no row, as planned. The 503 path uses the existing `DatabaseUnavailable` handler through `db.run`. No test covers it, but it is not an acceptance criterion. ✔

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
