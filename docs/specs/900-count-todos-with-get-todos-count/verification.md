# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 3f424ec · **Base:** 2449d1c · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos`, `::test_count_follows_changes` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-43` | asserts `200`, `content-type` starts with `application/json`, body exactly `{"count": 3}`; second test shows the count follows a delete (2 -> 1) |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-43` | asserts `200` and body exactly `{"count": 0}`; the autouse `_fresh_database` fixture (`tests/conftest.py:74-81`) drops the table per test, so the empty state is real |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_valid_body_is_404`, `::test_count_route_delete_is_404`, `::test_count_route_patch_invalid_body_is_422_first` | `src/todo_api/todos/router.py:57-62`, `:73-77` (unchanged, `parse_id("count")` is `None`) | PATCH with `{"done": true}` and DELETE both assert `404` with the full `todo_not_found` body and that the stored todo is untouched; the diff touches no existing handler (`patch_todo`, `delete_todo`, `list_todos`, `create_todo`) |

## Non-goals

No filtering, paging or query parameters on `/todos/count`; no existing endpoint changed (diff adds only `count_todos` in router and repository). No gitops, configuration or schema change (`count(*)` over the existing table). No template-owned files touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 by `cplat deps patch` to clear audit CVEs; acceptable (security fix, lockfile only, not a configuration change of the service). Note: the lockfile header `revision` also went from 5 to 3, suggesting an older uv wrote it; harmless for resolution, but worth re-locking with the project's uv if CI ever flags it.
- Task t1 is `done: true`; no other tasks.

## Contract

Matches `design.md`: `GET /todos/count` returns `JSONResponse({"count": n})` with no other fields, computed by `SELECT count(*) FROM todos` through `db.run` (inherits the `503 unavailable` path); only `GET` is registered on `/count`, declared before the `/{todo_id}` routes; PATCH/DELETE fall through to the id handlers, and an invalid PATCH body still answers `422 invalid_request` first. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
