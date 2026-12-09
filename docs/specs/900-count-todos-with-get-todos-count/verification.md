# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 348601e · **Base:** 8f86aff · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40-42`, `src/todo_api/todos/repository.py:38-44` | Creates three todos (each asserted 201), asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}`. Count is `SELECT count(*)` in the database, as design.md decides. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40-42`, `src/todo_api/todos/repository.py:38-44` | Per-test table drop (`tests/conftest.py:74-81`) guarantees no todos; asserts `200` and body `== {"count": 0}`. |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_and_delete_are_not_found` | `src/todo_api/todos/router.py:56-61`, `src/todo_api/todos/router.py:72-76` (unchanged) | `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` both asserted `404`, body `== {"error": {"code": "todo_not_found", ...}}` and equal in status and body to a DELETE of an unknown UUID; the existing todo is still listed afterwards. `parse_id("count")` yields `None` -> `_not_found()`; the handlers have no diff. The rest of "existing endpoints do not change" is covered by the unchanged `tests/test_todos_api.py` suite, which passes in `devbox run ci`. |

## Non-goals

No filtering, paging or query parameters on the count route; `list_todos`, `create_todo`, `patch_todo`, `delete_todo` have no diff. No gitops, configuration or schema change (no migration, no env var, no `services.yaml`). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 CVE patch made by `cplat deps patch` in phase 3; acceptable. Side note: the lockfile header `revision` went 5 -> 3, which suggests an older `uv` rewrote the lock; harmless for resolution, but worth checking that CI's `uv` does not churn it back.
- Spec docs (`spec.md` status to `building`, `plan.md`, `design.md`) are pipeline artefacts, not code; acceptable.
- Task t1 is `done: true`; no task without `done`. No `ux.md` (service, no UI).

## Contract

Matches `design.md`: `GET /todos/count` -> `200`, `application/json` (FastAPI `JSONResponse`), `{"count": <int>}` via `app.state.db.run`, so database errors follow the existing path; PATCH/DELETE on `/todos/count` fall through to `{todo_id}` routes and return the existing `todo_not_found` 404. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
