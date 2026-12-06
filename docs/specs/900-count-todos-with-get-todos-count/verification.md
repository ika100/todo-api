# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** bd435bb · **Base:** 9b1bb33 · **Trace:** 2/2 criteria named by tests (missing: none)

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:51`, `src/todo_api/todos/repository.py:50` | Creates three todos, then asserts status `200`, `content-type` starting with `application/json`, and the parsed body `== {"count": 3}`. The handler returns `JSONResponse({"count": n})` and `n` comes from a single `SELECT count(*) FROM todos`. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_count_route_does_not_shadow_patch`, `::test_count_route_does_not_shadow_delete` | `src/todo_api/todos/router.py:51` (GET only), `src/todo_api/todos/router.py:57-62`, `src/todo_api/todos/router.py:73-77` | Empty DB (the autouse `_fresh_database` fixture drops the table, `tests/conftest.py:74`) gives `200` and `{"count": 0}`. `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` each give `404`, with the body equal to the full `todo_not_found` envelope. Only GET is registered on `/count`, so the existing `parse_id` -> `_not_found()` path answers both. "Existing endpoints do not change": the diff only adds code to `router.py` and `repository.py`. The existing suites (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) pass in the green `devbox run ci` run. |

## Non-goals

No filtering or paging was added, and no other endpoint changed. No gitops, configuration or schema change was made: `SCHEMA_SQL` is untouched and no env var was added. No template-owned layout was changed. ✔

## Deviations from the plan

- `uv.lock` was changed by commit bd435bb (filelock 4.2.4 -> 4.3.0, a CVE fix). It is in no task's `files`. Acceptable: the `security` gate needed it, and it changes no runtime code. One side effect to note: the lockfile header `revision` went **down** from 5 to 3, which points to an older `uv` writing the file. This is harmless for resolution but may churn on the next lock with a newer `uv`. Acceptable.
- `docs/specs/900-.../spec.md` (status `building`, plus a changelog line), `plan.md` and `design.md` changed. This is pipeline bookkeeping and acceptable.
- All tasks are `done: true` (t1). All other changed files (`repository.py`, `router.py`, `README.md`) are in t1's `files`. The test file `tests/test_todos_count.py` is the acceptance test file the plan calls for.

## Contract

Matches `design.md`: a GET-only route, `200 {"count": int}` as JSON, and the request runs through `request.app.state.db.run`, so it gets the shared `503 unavailable` mapping. `PATCH` and `DELETE /todos/count` still answer `404 todo_not_found`. The route is declared before the id routes, as the design asks. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
