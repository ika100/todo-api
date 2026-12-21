# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** bacade2 · **Base:** a129391 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_of_three_todos`, `::test_count_ignores_query_parameters` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:39-50` | asserts status 200, `application/json`, body exactly `{"count": 3}` and an int value |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_with_no_todos`, `::test_count_on_fresh_database_without_table`, `::test_count_follows_deletes` | `src/todo_api/todos/repository.py:39-50` (`UndefinedTable` -> 0 at :42-45) | asserts 200 and body exactly `{"count": 0}`, also with the table dropped under a running app |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found`, `::test_patch_count_invalid_body_keeps_422` | `src/todo_api/todos/router.py:57-84` (unchanged; only `GET /count` added at :40) | asserts 404 with the full `todo_not_found` error body for `PATCH {"done": true}` and `DELETE`, and that `GET /todos` still returns the todo unchanged; the diff touches no existing handler |

## Non-goals

No filtering or paging: query parameters are ignored (`test_count_ignores_query_parameters`), the handler reads none. No other endpoint changed (router diff adds one route only). No gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned files changed. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 security patch (commit bacade2, `cplat deps patch`). Acceptable as a CVE fix; note the lockfile `revision` also went 5 -> 3, which suggests an older `uv` rewrote the file; worth checking it does not churn on the next `uv lock`.
- `repository.count_todos` catches `UndefinedTable`, rolls back and returns 0, which the design pseudocode does not have (design expected the lazy schema creation to cover a missing table, but `Database._schema_ready` is cached, so a table dropped under a running app is not recreated). Acceptable: it keeps the contract (`{"count": 0}` with no table) and adds no schema or guard code on other routes.
- spec.md `status: building` and changelog line: pipeline bookkeeping, acceptable.

## Contract

Matches `design.md`: `GET /todos/count` -> `200 {"count": <int>}` as `application/json` through `Database.run` (deadline and `503 unavailable` inherited); only `GET` registered; `PATCH`/`DELETE /todos/count` reach the existing `/{todo_id}` handlers and answer `404 todo_not_found`, invalid PATCH body keeps `422`. ✔

All plan tasks done (`t1: done: true`).

## Mutation check (report only)

2 of 6 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
