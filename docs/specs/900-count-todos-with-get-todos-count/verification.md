# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 6245f5a · **Base:** 8d6e312 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos, asserts `200`, `content-type` starts with `application/json`, parsed body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` (`tests/conftest.py:74`) drops the table, so no todos; asserts `200` and `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_unknown_id`, `::test_delete_count_is_unknown_id`, `::test_count_route_leaves_todos_untouched[patch,delete]` | `src/todo_api/todos/router.py:40` (GET only), `:57`, `:73`, `:30` | PATCH with `{"done": true}` and DELETE both assert `404` and the full `todo_not_found` body (same constant as `tests/test_todos_api.py:17`); a kept todo stays unchanged; existing endpoint code untouched, existing suite green |

## Non-goals

No filtering, paging, or change to other endpoints (`list_todos`, `create_todo`, `patch_todo`, `delete_todo` unchanged in the diff). No gitops, configuration or schema change. No template-owned layout change (API service). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 (commit 6245f5a, CVE fix to pass the security gate); acceptable. The lockfile header `revision` also went from 5 to 3 (written by an older uv); acceptable, harmless, but worth noting in the PR.
- Task t1 is `done: true`; files changed match its `files`. ✔

## Contract

Matches `design.md`: `GET /todos/count` registered on the `/todos` router for GET only, count via one `SELECT count(*) FROM todos` through `app.state.db.run` (shares the `503 unavailable` path); PATCH/DELETE `/todos/count` fall through to the `/{todo_id}` handlers and answer `todo_not_found`. ✔

## Test review

No unresolved test-review findings; no suppressions, tightened tests or deferred approvals; `cplat spec test-diff` reports no acceptance test changed.

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
