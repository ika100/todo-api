# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 7e879f9 · **Base:** 6c19e5e · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos via `POST /todos`, asserts `200`, `Content-Type` starts with `application/json`, decoded body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` (`tests/conftest.py:74`) drops the table per test, so no todos; asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_not_found`; existing `tests/test_todos_api.py`, `tests/test_todos_title_patch.py` | `src/todo_api/todos/router.py:56-61`, `:72-76` (unchanged `parse_id` -> `_not_found`) | asserts `404` and the full `todo_not_found` body for `PATCH` with `{"done": true}` and for `DELETE`; route registered GET-only; no id handler or other endpoint changed in the diff; existing endpoint tests green per the CI run |

## Non-goals

No filtering, paging, or change to the other endpoints; no schema, configuration or gitops change (`SCHEMA_SQL` untouched). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files` (filelock 4.2.4 -> 4.3.0 via `cplat deps patch` to clear audit CVEs); acceptable: a dependency security patch, no new dependency, no runtime behaviour change for this feature.
- Task t1 is `done: true`; `README.md` line added as planned.

## Contract

Matches `design.md`: `200 {"count": <int>}` with no other fields, one `SELECT count(*) FROM todos` through `db.run` (so the `503 unavailable` mapping is shared with `GET /todos`), `PATCH`/`DELETE /todos/count` answer `404 todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
