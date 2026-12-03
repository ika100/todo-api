# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 10da69a · **Base:** 15136ae · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_returns_three` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body exactly `{"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_empty_is_zero`, `tests/test_todos_count.py::test_count_route_does_not_shadow_id_routes` | `src/todo_api/todos/router.py:40` (GET only), `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged id routes, `parse_id("count")` gives `None`, so 404) | asserts `200 {"count": 0}`; `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` give `404` with the exact `todo_not_found` body. "Existing endpoints do not change": no existing route, handler or test file changed in the diff; existing suite green per the Phase 3 run |

## Non-goals

No filtering, paging, query-parameter handling or change to other endpoints; no gitops, configuration or schema change (`SCHEMA_SQL` untouched, no migration). No template-owned layout changes. ✔

## Deviations from the plan

None. Every changed source file (`repository.py`, `router.py`, `README.md`) is in t1's `files`; t1 is `done: true`; the new test file is the harness the design names (`tests/test_todos_count.py`). The spec docs under `SPEC_DIR` are pipeline artefacts.

## Contract

Matches `design.md`: `GET /todos/count` returns `JSONResponse({"count": n})` from `SELECT count(*) FROM todos` through `Database.run` (so the 503 mapping applies); only `GET` is registered for `/count`, the id routes have no special case. ✔

## Unresolved test-review findings

None (2 findings raised, all resolved before the build).

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
