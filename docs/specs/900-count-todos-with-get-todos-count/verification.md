# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 0ecee8b · **Base:** 0406a29 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos on a freshly dropped table (`tests/conftest.py:75`), asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | empty table per test; asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_and_delete_are_not_found`; unchanged spec 001/002 suites (`tests/test_todos_api.py`, `tests/test_todos_title_patch.py`) | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged id handlers), `src/todo_api/todos/validation.py:67` | PATCH with `{"done": true}` and DELETE both assert `404` and the exact `todo_not_found` body (message matches `src/todo_api/errors.py:16`); no PATCH/DELETE route on `/count` and no `"count"` special case added; other handlers untouched in the diff |

## Non-goals

No filtering, paging, or change to other endpoints; no gitops, configuration or schema change (`SCHEMA_SQL` untouched). No template-owned layout changes. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `cplat deps patch` bumped filelock 4.2.4 -> 4.3.0 for CVEs to pass the security gate; acceptable.
- `docs/specs/900-.../spec.md` status/changelog set to `building`, and `design.md`/`plan.md` added: pipeline bookkeeping; acceptable.
- `repository.count_todos` raises `RuntimeError` when no row comes back instead of the design pseudocode's `return 0`; `SELECT count(*)` always returns one row, so behaviour is identical; acceptable.
- Task t1 is `done: true`.

## Contract

Matches `design.md`: `GET /todos/count` via `Database.run` (so the existing `503` path applies), body exactly `{"count": <int>}`; PATCH/DELETE on `/todos/count` fall through to `/todos/{todo_id}`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
