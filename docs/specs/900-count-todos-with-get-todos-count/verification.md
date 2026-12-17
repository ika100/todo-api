# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 18ac98b · **Base:** e0a87fc · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}`; one `SELECT count(*)` via `db.run` as the design decides |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` (`tests/conftest.py:74`) drops the table per test, so the store is empty; asserts `200` and `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_are_not_found`; existing `tests/test_todos_api.py` (unchanged) | `src/todo_api/todos/router.py:56`, `src/todo_api/todos/router.py:72` (unchanged; `parse_id("count")` fails) | PATCH with `{"done": true}` and DELETE each assert `404` and the full `todo_not_found` body; the todo survives (list length 1). Only `GET` is registered on `/count`; `patch_todo`/`delete_todo` are untouched |

## Non-goals

No filtering, paging, or change to other endpoints; the diff to `router.py` only adds the GET handler. No gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned layout changes. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 to clear audit CVEs (`cplat deps patch`); acceptable, a security dependency bump with no code impact. The lock header also moves `revision = 5` -> `3` (lockfile format written by the uv version used); acceptable, harmless, but worth noting.
- `tests/test_todos_count.py` is in no task's `files`: the acceptance tests written by the testers before coding, as the plan states; acceptable.
- Spec/plan/design docs changed: spec status to `building`, plan/design added; acceptable.
- t1 is `done: true`. No `ux.md` (service, no screens).

## Contract

Matches `design.md`: `GET /todos/count` -> `200 {"count": n}` with JSON content type, no body read, via the existing `db.run` path (so `503 unavailable` is inherited); PATCH/DELETE `/todos/count` -> `404 todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
