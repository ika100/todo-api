# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** f876251 · **Base:** 9b3c636 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos (each asserted `201`), asserts `200`, `content-type` starts with `application/json`, body equals `{"count": 3}`; one `SELECT count(*) FROM todos` through `db.run` as the design decides |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | fixture drops the table (`tests/conftest.py:71`), so the test also covers the not-yet-created table; asserts `200` and body equals `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_unknown_id`, `tests/test_todos_count.py::test_delete_count_is_unknown_id` | `src/todo_api/todos/router.py:56`, `src/todo_api/todos/router.py:72` (unchanged) | PATCH with `{"done": true}` and DELETE assert `404` and the exact `todo_not_found` body; the message matches `MSG_TODO_NOT_FOUND` (`src/todo_api/errors.py:16`). Only GET is registered on `/count`; the router diff only adds a route, `patch_todo`, `delete_todo` and `parse_id` are untouched, and the existing test suite passes |

## Non-goals

No filtering, paging or change to other endpoints (the router diff only adds `count_todos`). No gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned layout change. ✔

## Deviations from the plan

- `uv.lock` changed though the plan says the lock file does not change: filelock 4.2.4 -> 4.3.0 by `cplat deps patch` (commit f876251) to clear CVEs that turned the `audit` gate red. Acceptable: a security fix unrelated to the feature, `pyproject.toml` untouched. Note: the lock header `revision` went from 5 to 3, which suggests an older uv rewrote it; harmless for resolution, but worth a look.
- `tests/test_todos_count.py` is in no task's `files`; acceptable, the plan assigns the acceptance tests to the testers in a new file.
- All tasks (t1) are `done: true`. No `ux.md` (service, no screens).

## Contract

Matches `design.md`: `GET /todos/count` returns `200` `application/json` `{"count": <int>}` with no other keys; the `503 unavailable` path comes from the shared `db.run` error mapping, as for `GET /todos`; PATCH/DELETE `/todos/count` reach the existing id routes and answer `404 todo_not_found`. ✔

## Docs

Blocks in `README.md` (features, usage) and `docs/api.md` cover AC-900.1, AC-900.2, AC-900.3; docs check ok, none missing.

- AC-900.1 / AC-900.2: `{"count": n}`, `application/json`, `{"count": 0}` with no todos match `router.py:40`. Port 8080 matches the Dockerfile.
- AC-900.3: the 404 `todo_not_found` for PATCH/DELETE matches `router.py:56`, `router.py:72`. The docs omit the spec's "valid body" qualifier: `parse_patch` runs before the id check (`router.py:58`), so `PATCH /todos/count` with an invalid body answers `422`, not `404`. Deviation, minor.
