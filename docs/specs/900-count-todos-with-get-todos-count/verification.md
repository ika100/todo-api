# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 3fc9d99 · **Base:** b4f56ae · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Creates three todos (each asserted `201`), then asserts `200`, `content-type` starting with `application/json`, body exactly `{"count": 3}`, and an `int` count. The count comes from `SELECT count(*) FROM todos` through `app.state.db.run`, as design.md specifies. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_empty_and_no_shadowing` | `src/todo_api/todos/router.py:40`, `router.py:57-62`, `router.py:73-77`, `src/todo_api/errors.py:16` | Each test starts with an empty database: the autouse `_fresh_database` fixture in `tests/conftest.py:74` drops the table. The test asserts `200 {"count": 0}`, `PATCH /todos/count` `{"done": true}` → `404` with the exact `todo_not_found` body, and `DELETE /todos/count` → `404` with the same body. The `/{todo_id}` handlers are unchanged and `parse_id("count")` returns `None`. "Existing endpoints do not change": the diff only adds code (no existing line changed) and the existing suite is green (Phase 3 `devbox run ci`). |

## Non-goals

No filtering, paging, configuration, schema or gitops change. No other endpoint changed: the diff to `router.py` is purely additive. No template-owned files were touched. ✔

## Deviations from the plan

- `tests/test_todos_count.py` is in no task's `files`. Acceptable: it is the acceptance test file the test-first phase writes.
- `docs/specs/900-*/{spec,plan,design}.md` changed (status `building`, plan and design added). Acceptable: these are pipeline artifacts.
- `repository.count_todos` raises `RuntimeError` when `fetchone()` returns `None`, a guard the design's pseudocode does not have. Acceptable: `count(*)` always returns one row, so the guard only satisfies the type checker and the contract does not change.
- Task t1 is `done: true`. ✔

## Contract

Matches `design.md`: `GET /todos/count` → `200 {"count": <int>}` with JSON content type, and it goes through `app.state.db.run`, so a database outage maps to the existing `503 unavailable`. The `404 todo_not_found` answers for `PATCH` and `DELETE /todos/count` are unchanged. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
