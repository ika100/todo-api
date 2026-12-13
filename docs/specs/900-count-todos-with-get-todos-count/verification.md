# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 8bc5f1b · **Base:** 443c60f · **Trace:** 3/3 criteria named by tests (`tests/test_todos_count.py`, none missing)

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Creates 3 todos via `POST /todos` (each asserted 201), asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` and the value is a JSON integer. Handler runs `SELECT count(*)` through `app.state.db.run` and returns `JSONResponse({"count": n})`. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Autouse `_fresh_database` (`tests/conftest.py:74`) drops the table per test, so "no todos" holds; asserts `200` and body `== {"count": 0}` with integer type. |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `tests/test_todos_count.py::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged) | `PATCH` with `{"done": true}` and `DELETE` on `/todos/count` assert `404` and the exact `todo_not_found` body. Only a `GET` route was added at `/count`, so other methods still fall through to `/{todo_id}` where `parse_id("count")` fails. "Existing endpoints do not change": the diff only adds lines to `router.py`/`repository.py`; existing test suite green in `devbox run ci`. |

## Non-goals

No filtering, paging, or change to other endpoints (diff is additive only: `router.py` +6, `repository.py` +8). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 for CVEs via `cplat deps patch`, needed for the `security` gate; acceptable. The bump also rewrote the lockfile header `revision = 5` -> `revision = 3` (written by a different uv version); harmless to resolution, acceptable, but worth noting in the PR.
- `docs/specs/900-.../spec.md` status `approved` -> `building` plus changelog line; pipeline bookkeeping, no criterion changed; acceptable.
- Task t1 is `done: true`; no other tasks. No `ux.md` (service, no UI).

## Contract

Matches `design.md`: `GET /todos/count` -> `200` `{"count": <int>}` with `application/json`; 503 mapping inherited from `app.state.db.run` as decided; `PATCH`/`DELETE /todos/count` unchanged `todo_not_found` 404; no 405 handlers added. ✔

RESULT: pass
NOT MET: none

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
