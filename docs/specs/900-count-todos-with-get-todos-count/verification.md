# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** d5623f3 · **Base:** 8fd67f7 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-43` | creates three todos (each asserted 201), asserts 200, `content-type` starting `application/json`, body exactly `{"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-43` | empty table guaranteed by the autouse `_fresh_database` fixture (`tests/conftest.py:74-81`); asserts 200 and body exactly `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_and_delete_are_not_found`; existing `tests/test_todos_api.py`, `tests/test_todos_title_patch.py` | `src/todo_api/todos/router.py:57-62`, `:73-77` (unchanged; `parse_id("count")` gives `None` → `_not_found()` at `:30-31`) | PATCH with `{"done": true}` and DELETE both asserted 404 with the full `todo_not_found` body, identical to the unknown-id body in `tests/test_todos_api.py:17`; `patch_todo`/`delete_todo` not touched in the diff, existing suites green in `devbox run ci` |

## Non-goals

No filtering, paging or change to other endpoints: the diff adds one route and one repository function only. No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 security bump by `cplat deps patch` in Phase 3 (commit d5623f3), plus lockfile `revision` 5 -> 3 written by the uv version in use. Acceptable: dependency patch for CVEs, no runtime code change, CI green.
- Task t1 has `done: true`; no other tasks. ✔

## Contract

Matches `design.md`: `GET /todos/count` → 200 JSON `{"count": <int>}` via `app.state.db.run(repository.count_todos)` (same error path as `GET /todos`); `SELECT count(*) FROM todos` read with `fetchone()`, `RuntimeError` on no row; handler named `count_todos_route` (design suggested `count_todos`; the plan asked for a non-shadowing name, acceptable). PATCH/DELETE `/todos/count` left to the existing `/{todo_id}` routes. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
