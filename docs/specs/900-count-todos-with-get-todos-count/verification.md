# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** c3deb1f · **Base:** a3e3bca · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:51-54`, `src/todo_api/todos/repository.py:50-56` | creates 3 todos via `POST /todos`, asserts `200`, `content-type` starts with `application/json`, parsed body `== {"count": 3}`, `count` is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:51-54`, `src/todo_api/todos/repository.py:50-56` | autouse `_fresh_database` (`tests/conftest.py:74-81`) drops `todos` per test, so the fixture really has no todos; asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found`; existing suite (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`, unchanged) | `src/todo_api/todos/router.py:57-62`, `:73-77` (unchanged `parse_id` → `todo_not_found`) | asserts `404` and the full `todo_not_found` body for `PATCH {"done": true}` and `DELETE`; only `GET /count` was registered, no other route changed in the diff |

## Non-goals

No filtering, paging or change to other endpoints; no gitops, configuration or schema change. `count(*)` is computed in the database as the design requires. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 dependency patch for CVEs, needed for green CI; acceptable. Note: the lockfile header `revision` also went from 5 to 3 (likely written by an older uv); harmless to behaviour, worth a glance at PR review.
- `spec.md` status/changelog update to `building`: pipeline bookkeeping; acceptable.
- Task t1 is `done: true`; all changed source files are within t1's `files`.

## Contract

Matches `design.md`: `GET /todos/count` → `200` `{"count": <int>}` via `app.state.db.run` (so the existing `503 unavailable` handling applies); no PATCH/DELETE handler and no `GET /{todo_id}` added. ✔

## Mutation check (report only)

2 of 4 mutants tested in 89 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
