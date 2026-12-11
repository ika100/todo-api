# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 4e63182 · **Base:** 17e89b6 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos`, `::test_count_ignores_query_parameters` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts `200`, `application/json`, body exactly `{"count": 3}` with an `int` value; the query-parameter test also enforces the contract's "query parameters ignored" |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/repository.py:38-41`, `src/todo_api/todos/router.py:40` | asserts `200` and `{"count": 0}` on an empty table |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:57-62`, `src/todo_api/todos/router.py:73-77` (unchanged) | PATCH with valid `{"done": true}` and DELETE assert `404` with the exact `todo_not_found` body; DELETE test also checks the existing todo survives. Existing endpoints unchanged: diff touches only the new route, and no existing test changed (test-diff) and the suite is green |

## Non-goals

No filtering, paging, or change to other endpoints: the only route added is `GET /todos/count`; query parameters are ignored. No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 (commit 4e63182) to clear the `audit` gate CVEs; also the lockfile `revision` field went 5 -> 3 (uv tool version difference, no resolution effect). Acceptable: security fix required for a green `ci`, no behaviour change.
- Task t1 is `done: true`; all its files match the diff.

## Contract

Matches `design.md`: `SELECT count(*)` in the repository run through `app.state.db.run` (same 503 handling), handler returns `JSONResponse({"count": n})` with an integer; PATCH/DELETE handlers and `validation.py` untouched. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 2 mutants of the changed code were caught by the acceptance tests (50 %; spec 152, report only).

Survived (a test that names the criterion would fail if it checked this):
- `src/todo_api/todos/repository.py:41 0 → 1`
