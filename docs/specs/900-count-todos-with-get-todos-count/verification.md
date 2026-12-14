# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 2d16d54 · **Base:** 04ce095 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos via `POST /todos`, asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}`; count is `SELECT count(*)` through `Database.run` as designed |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | per-test table drop (`tests/conftest.py` `_fresh_database`) gives an empty database; asserts `200`, body `== {"count": 0}` and an `int` value |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_is_not_found`, `tests/test_todos_count.py::test_count_route_delete_is_not_found` | `src/todo_api/todos/router.py:56-61`, `src/todo_api/todos/router.py:72-76` (unchanged) | `PATCH` with `{"done": true}` and `DELETE` both assert `404` and the exact `todo_not_found` body; diff touches no existing handler, existing endpoint tests pass in `devbox run ci` |

## Non-goals

No filtering, paging or query parameters; no change to other endpoints (diff adds only `count_todos` in repository and router). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped `filelock` 4.2.4 -> 4.3.0 for CVEs so the `security` gate passes; acceptable. Note: the lockfile header `revision` also went 5 -> 3, which suggests an older `uv` rewrote it; harmless for resolution, but worth a look if a newer `uv` rewrites it back.
- `docs/specs/900-.../{design,plan,spec}.md`: spec workflow artefacts (status `building`, changelog); acceptable.
- Repository adds a `None` row guard (`RuntimeError`) not in the pseudocode; needed for typing, unreachable for `count(*)`; acceptable.

## Contract

Matches `design.md`: `GET /todos/count` static route, `200 {"count": <int>}` via `JSONResponse`, database errors via unchanged `Database.run` (503 `unavailable`), id routes unchanged. ✔

All tasks (`t1`) are `done: true`. No `ux.md` (service shape).

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
