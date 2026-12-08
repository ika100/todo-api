# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 0429061 · **Base:** 810dd21 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos (each asserted `201`), asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` and count is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | autouse `_fresh_database` (`tests/conftest.py:74`) drops the table per test; asserts `200` and body `== {"count": 0}` (int) |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_and_delete_are_not_found` | `src/todo_api/todos/router.py:56-61`, `:72-76` (unchanged; `parse_id("count")` is `None`) | asserts `404` and the full `todo_not_found` body (message equals `MSG_TODO_NOT_FOUND`, `src/todo_api/errors.py:16`) for `PATCH {"done": true}` and `DELETE`; the existing todo survives. Existing endpoint code has no diff; their own suites ran green |

## Non-goals

No filtering, paging, or change to other endpoints (diff to `router.py` adds only the `GET /count` handler). No gitops, configuration or schema change (`SCHEMA_SQL` untouched, no migration). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 for CVEs (commit 0429061, `cplat deps patch`) to make `devbox run security` pass; acceptable. Note: the same commit changed the lockfile header `revision = 5` -> `revision = 3` (lockfile written by an older uv); harmless for resolution but worth a look.
- `docs/specs/900-.../{spec,design,plan}.md` changed: spec status `building` + changelog, design and plan added by the pipeline; acceptable.
- `tests/test_todos_count.py` added: the acceptance tests the plan assigns to the testers, not a task; acceptable.
- All tasks `done: true`. README change matches the plan's exact line and link.

## Contract

Matches `design.md`: `GET /todos/count` returns `200 application/json {"count": <int>}` via `app.state.db.run` (existing 503 path unchanged); `PATCH`/`DELETE /todos/count` fall through to `/{todo_id}` and answer `404 todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
