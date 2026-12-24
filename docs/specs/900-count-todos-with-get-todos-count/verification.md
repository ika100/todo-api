# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** d3f9da0 · **Base:** accdb2c · **Trace:** 3/3 criteria named by tests (`tests/test_todos_count.py`, none missing)

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Creates three todos (each asserted `201`), asserts `200`, `content-type` starting `application/json`, body `== {"count": 3}`. Per-test `DROP TABLE` (`tests/conftest.py:74`) makes the count exact. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Fresh database, asserts `200` and body `== {"count": 0}`. |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:40` (`@router.get` only), `router.py:57-62`, `router.py:73-77` | `PATCH` with `{"done": true}` and `DELETE` both assert `404` and the full `todo_not_found` body. Only a GET route is added, so both methods still reach `/{todo_id}`; `patch_todo`, `delete_todo`, `list_todos`, `create_todo` are untouched in the diff, and the existing suites (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) are unchanged and green per the phase-3 run. |

## Non-goals

No filtering, paging or query parameters on the count route; no change to the other endpoints (diff of `router.py` adds only the count handler). No gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned layout change. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped `filelock` 4.2.4 -> 4.3.0 for CVEs (commit d3f9da0) so `devbox run security` passes; the lockfile header `revision` also went 5 -> 3 (uv version difference). Acceptable: dependency-only, no runtime code change, CI green.
- `docs/specs/900-.../{spec,plan,design}.md` changed: pipeline status, plan and design files. Acceptable.
- Task t1 has `done: true`; implementation follows the notes (README line and spec link added as specified).

## Contract

Matches `design.md`: `GET /todos/count` returns `JSONResponse({"count": n})` via `app.state.db.run` (shares the `503 unavailable` mapping), GET-only registration as decided. The `503` path has no acceptance test, but it is not an acceptance criterion. ✔

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
