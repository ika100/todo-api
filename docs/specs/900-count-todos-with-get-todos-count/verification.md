# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 08b1ad0 · **Base:** 4d2ce36 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-41` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body decoded `== {"count": 3}`; count is `SELECT count(*) FROM todos` as designed |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:41` | autouse `_fresh_database` (`tests/conftest.py:74-81`) drops the table per test, so the database is empty; asserts `200` and `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_todo_not_found`, `tests/test_todos_count.py::test_delete_count_is_todo_not_found` | `src/todo_api/todos/router.py:57-62`, `src/todo_api/todos/router.py:73-77` (unchanged) | `PATCH` with `{"done": true}` and `DELETE` assert `404` with the full `todo_not_found` body; route registered as `GET` only, so both fall through to `/{todo_id}` and `parse_id("count")`. Existing endpoints untouched in the diff; existing suites green in CI |

## Non-goals

No filtering, paging or change to other endpoints (diff adds one route and one query only). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 by `cplat deps patch` to clear CVEs that failed the security gate; acceptable (security patch, no new dependency). The lockfile `revision` field also moved 5 -> 3 (written by the resolving uv version); harmless, noted.
- `docs/specs/900-*/spec.md`, `plan.md`, `design.md`: pipeline artifacts (status to `building`, plan and design); acceptable.
- All tasks (`t1`) have `done: true`.

## Contract

Matches `design.md`: `GET /todos/count` -> `200` `{"count": n}` via `request.app.state.db.run(...)` (existing `503 unavailable` path applies); `PATCH`/`DELETE /todos/count` -> unchanged `404 todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 2 mutants of the changed code were caught by the acceptance tests (50 %; spec 152, report only).

Survived (a test that names the criterion would fail if it checked this):
- `src/todo_api/todos/repository.py:41 0 → 1`
