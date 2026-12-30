# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** bbd5ef9 · **Base:** af0a447 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts `200` and body `== {"count": 0}`; empty state guaranteed by the autouse `_fresh_database` fixture (`tests/conftest.py:74`) |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_stay_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (no `/count` PATCH/DELETE registered) | `PATCH {"done": true}` and `DELETE` on `/todos/count` assert `404` with the exact `todo_not_found` body (message matches `src/todo_api/errors.py:16`); the existing list, PATCH and DELETE on a real id are checked unchanged |

## Non-goals

No filtering, paging, or change to the other endpoints (the existing handlers in `router.py` are untouched; only the new `/count` handler and `count_todos` query were added). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: the filelock 4.2.4 -> 4.3.0 security bump (commit bbd5ef9) needed to clear the audit gate; acceptable. Side note: the lock header `revision` went from 5 to 3, which suggests an older uv rewrote the lock; harmless for resolution, but worth regenerating with the project's uv on the next lock change.
- All tasks (`t1`) are `done: true`; no task lacks `done`. No `ux.md` (service without UI).

## Contract

Matches `design.md`: `GET /todos/count` returns `200` `{"count": n}` via `JSONResponse` through `app.state.db.run` (same deadline/503 path); only GET is registered, so PATCH/DELETE fall through to `/{todo_id}` and `parse_id` yields `404 todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 2 mutants of the changed code were caught by the acceptance tests (50 %; spec 152, report only).

Survived (a test that names the criterion would fail if it checked this):
- `src/todo_api/todos/repository.py:41 0 → 1`

## Docs

| File | Criteria | Check |
|---|---|---|
| `README.md` | AC-900.1, AC-900.2, AC-900.3 | matches the code |
| `docs/api.md` | AC-900.1, AC-900.2, AC-900.3 | matches the code: 200 body, `todo_not_found` message equals `src/todo_api/errors.py:16`, PATCH body is parsed before the id so an invalid body gives 422 (`router.py:59`) |

Docs check ok; no missing criteria.
