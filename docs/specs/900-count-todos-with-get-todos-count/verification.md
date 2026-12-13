# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 6a35f78 · **Base:** 71510ba · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos, asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}`, count is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` drops the table per test (`tests/conftest.py:74`); asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_patch_is_not_found`, `tests/test_todos_count.py::test_count_delete_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged) | `PATCH {"done": true}` and `DELETE` on `/todos/count` assert `404` with the exact `todo_not_found` body; the existing todo survives. The `/{todo_id}` routes are untouched in the diff; the existing suite passed (`devbox run ci` green) |

## Non-goals

No filtering, paging or change to other endpoints: the diff only adds `count_todos` (repository) and the `GET /count` route; `/{todo_id}` routes and `validation.py` are untouched. No gitops, configuration or schema change. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files` (filelock 4.2.4 -> 4.3.0 via `cplat deps patch`, commit 6a35f78, to clear CVEs blocking the `security` gate). Acceptable: a lock-only security patch, no new dependency or feature. Note: the lockfile header `revision` also went 5 -> 3 (written by an older uv); harmless but worth a look if a later `uv lock` rewrites it.
- `repository.count_todos` raises `RuntimeError` when `fetchone()` returns `None` (`src/todo_api/todos/repository.py:41`), absent from the design pseudocode. Acceptable: a typing guard for an impossible case (`count(*)` always returns one row).
- Task t1 is `done: true`; no other tasks. No `ux.md` (service spec).

## Contract

Matches `design.md` § Contract: `GET /todos/count` returns `JSONResponse({"count": n})` with an `int` from `SELECT count(*) FROM todos`, routed through `app.state.db.run` so the existing `DatabaseUnavailable` -> `503` handling applies. The `503` path has no test of its own; the criteria do not require one. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
