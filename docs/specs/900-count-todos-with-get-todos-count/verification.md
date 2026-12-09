# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 0bfe432 · **Base:** 7af029f · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_of_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `application/json`, body exactly `{"count": 3}`, count an int (not bool) |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_of_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | empty table (autouse per-test drop, `tests/conftest.py:74`); asserts `200`, body exactly `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_are_unknown_id` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged), `src/todo_api/todos/router.py:31` | PATCH with `{"done": true}` and DELETE on `/todos/count` assert `404`, the `todo_not_found` body, and byte equality with an unknown-id answer; `GET /todos` still returns the existing todo; the rest of the existing suite covers the other endpoints, and the diff leaves their handlers untouched (guard) |

## Non-goals

No filtering, paging or change to other endpoints: the diff only adds `count_todos` (repository) and the `GET /count` route. No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped filelock 4.2.4 -> 4.3.0 for CVEs so that `devbox run ci` (security) passes; lockfile only, no runtime code. Acceptable.
- Spec docs (`spec.md`, `plan.md`, `design.md`) changed: status/plan bookkeeping, not code. Acceptable.
- All tasks (`t1`) have `done: true`.

## Contract

Matches `design.md`: `SELECT count(*) FROM todos` in the database, static route on the existing `/todos` router via the shared `db.run` path, `JSONResponse({"count": n})` with an int; PATCH/DELETE id handlers unchanged. ✔

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
