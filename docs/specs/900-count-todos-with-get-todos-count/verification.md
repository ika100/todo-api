# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 6ce7d71 · **Base:** e4358c7 · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_of_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` (exact, no extra fields) |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_of_no_todos`, `::test_patch_count_is_unknown_id`, `::test_delete_count_is_unknown_id` | `src/todo_api/todos/router.py:40`; unchanged `router.py:57-62` (PATCH) and `router.py:73-77` (DELETE) via `parse_id("count")` → `None` | asserts `200 {"count": 0}` on a fresh table; `PATCH {"done": true}` and `DELETE` on `/todos/count` answer `404` with the exact `todo_not_found` body. "Existing endpoints do not change": no diff to other handlers; existing `tests/` suite passes in `devbox run ci` |

## Non-goals

No filtering, paging or change to other endpoints (diff touches only the new route and query). No gitops, configuration or schema change. No template-owned files touched. ✔

## Deviations from the plan

None. All changed source files are in t1's `files`; t1 is `done: true`. The only addition beyond the pseudocode is a `RuntimeError` guard for a `None` row in `repository.py:41` (needed for typing; unreachable for `count(*)`); acceptable.

## Contract

Matches `design.md`: `GET /todos/count` returns `{"count": n}` from `SELECT count(*) FROM todos` through `db.run` (so the 503 mapping applies); PATCH/DELETE handlers unchanged. ✔

## Test run

`devbox run ci` green; acceptance tests pass 3x repeated. One timing flake in untouched `tests/test_todos_api.py::test_unreachable_database_hanging` on the first run, green on re-run (not related to this change). `cplat spec test-diff`: no acceptance test changed.

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
