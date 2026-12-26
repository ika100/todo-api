# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** aa04f99 · **Base:** db667e1 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_of_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `application/json`, body exactly `{"count": 3}` with an int (not bool); count via `SELECT count(*)` as designed |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_of_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` drops the table per test; asserts `200` and body exactly `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_unknown_id`, `tests/test_todos_count.py::test_delete_count_is_unknown_id` | `src/todo_api/todos/router.py:57-84` (unchanged; `parse_id("count")` -> `_not_found()`) | asserts `404`, `todo_not_found` code and message, body equal to an unknown-uuid answer, and the list unchanged afterwards; only `GET` is registered on `/count`, id routes untouched in the diff |

## Non-goals

No filtering, paging or change to other endpoints (diff adds one route and one query only). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped filelock 4.2.4 -> 4.3.0 for CVEs; acceptable (security patch, lockfile only, CI green). Note: the lockfile header `revision` went from 5 to 3, which suggests the patch step ran an older `uv`; harmless for this spec, worth watching.
- Spec docs (`spec.md` status `building`, `plan.md`, `design.md`) changed as part of the pipeline; acceptable.
- Task t1 is `done: true`; no task without `done`. No `ux.md` (service). 

## Contract

Matches `design.md`: `GET /todos/count` -> `200 {"count": <int>}` via `request.app.state.db.run(repository.count_todos)`; PATCH/DELETE on `/todos/count` fall through to the existing id routes with the existing 404. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
