# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 5318cb2 · **Base:** 2f49bb3 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos through `POST /todos`, asserts `200`, `Content-Type` starts with `application/json`, decoded body `== {"count": 3}` and `count` is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | the autouse `_fresh_database` fixture drops the table per test, so the database is empty; asserts `200` and decoded body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_rejects_patch_as_unknown_id`, `tests/test_todos_count.py::test_count_route_rejects_delete_as_unknown_id` | `src/todo_api/todos/router.py:57-62`, `src/todo_api/todos/router.py:73-77` (unchanged; `parse_id("count")` is `None`) | asserts `404` with the exact existing `todo_not_found` body for `PATCH {"done": true}` and `DELETE`, and that the existing todo is untouched; existing endpoints are guarded by the unchanged `tests/test_todos_api.py` (no diff) and the green full suite |

## Non-goals

No filtering, paging or change to other endpoints: the diff to `router.py` only adds the `GET /todos/count` handler; `list_todos`, `create_todo`, `patch_todo`, `delete_todo` are unchanged. No gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned layout change. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files` (commit 5318cb2, filelock 4.2.4 -> 4.3.0 for CVEs via `cplat deps patch`, needed for the `security` gate). Acceptable: a transitive lockfile patch bump, no new dependency, `pyproject.toml` unchanged. The same diff also changes the lockfile header `revision = 5` to `revision = 3` (written by a different uv version); harmless for resolution, worth a look at PR review.
- `docs/specs/900-.../spec.md` changed (status `building`, Changelog line): pipeline bookkeeping, acceptable.
- All tasks (`t1`) are `done: true`; README change matches the t1 notes. ✔

## Contract

Matches `design.md`: `count_todos` runs one `SELECT count(*) FROM todos` through `db.run` (`repository.py:38-43`, `router.py:42`), returns `JSONResponse({"count": n})` with no other fields; the id routes get no new code. The `503` path and `POST /todos/count -> 405` are inherited from existing handling and are not criteria. ✔

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).

## Docs

Docs check: ok (`README.md`, `docs/api.md`), covers AC-900.1, AC-900.2, AC-900.3, none missing.

- `README.md` Features and Usage blocks: the count answer, `0` when empty, the 404 on `PATCH`/`DELETE` and the curl example (port 8080 matches the Dockerfile) agree with `router.py:40-43` and the criteria.
- `docs/api.md` `GET /todos/count`: `200` body, `503 unavailable` (message equals `MSG_UNAVAILABLE`), `404 todo_not_found` (message equals `MSG_TODO_NOT_FOUND`), `405 method_not_allowed` for `POST` (`errors.py:21`), and "PATCH body validated first" (`router.py:59` parses the body before the id) all match the code.
- Deviations: none. The `503`, `405`, query-parameter and invalid-PATCH-body statements document inherited behaviour that no criterion covers; they are accurate but untested by the acceptance tests.
