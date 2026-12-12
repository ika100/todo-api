# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** ebf675a · **Base:** 29575c1 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos via `POST /todos`; asserts `200`, `content-type` starts with `application/json`, decoded body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | fresh table per test (`tests/conftest.py:74` autouse drop); asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged; `parse_id("count")` fails -> `_not_found()`) | PATCH sends valid body `{"done": true}`; both assert `404` and the exact `todo_not_found` error body. Existing handlers untouched in the diff; existing suite (`tests/test_todos_api.py`) green per the run summary |

## Non-goals

No filtering, paging, or change to other endpoints: the diff adds one route and one query only. No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 by `cplat deps patch` for the CVE audit gate. Acceptable (security gate, not feature code). Note: the lock's `revision` header also went from 5 to 3 (a different uv version re-wrote it); harmless but worth a glance.
- `repository.py:41` adds a `row is None` guard (`RuntimeError`) not in the design pseudocode; acceptable (type narrowing for mypy, unreachable for `count(*)`).
- t1 is `done: true`. No other files outside task `files` besides spec docs.

## Contract

Matches `design.md`: `GET /todos/count` returns `200` `{"count": <int>}` as `application/json` through `app.state.db.run`, so a database outage reaches the existing `DatabaseUnavailable` 503 handler; PATCH/DELETE fall through to `/{todo_id}`. ✔

## Mutation check (report only)

1 of 4 mutants tested in 92 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
