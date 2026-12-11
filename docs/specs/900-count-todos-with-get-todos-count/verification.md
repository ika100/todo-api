# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 38ce3da · **Base:** f3c7c12 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos via `POST /todos`; asserts `200`, `content-type` starts with `application/json`, parsed body `== {"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | fresh table per test (`tests/conftest.py:74`); asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_stay_unknown_id` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged; only `GET` registered on `/count` at `router.py:40`) | asserts `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` both give `404` with the exact `todo_not_found` body; the existing todo survives the DELETE. The diff shows no existing handler changed; the existing endpoint suites still pass (test-fast green) |

## Non-goals

No filtering, paging or query parameters; no existing handler, schema, error module or gitops/config file changed. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed (filelock 4.2.4 -> 4.3.0, commit 38ce3da) and is in no task's `files`: acceptable, a security patch the `audit` gate required; no `pyproject.toml` or runtime-code change. The lockfile header `revision` also went 5 -> 3 (uv version difference); harmless, but worth a glance in the PR.
- `spec.md` status `approved` -> `building` with a Changelog line: acceptable, pipeline bookkeeping.
- All tasks (`t1`) have `done: true`; touched source files match `t1.files`.

## Contract

Matches `design.md`: count computed with `SELECT count(*) FROM todos` (`repository.py:39`), route goes through `request.app.state.db.run` (`router.py:42`) so the existing `503` path applies, only `GET` on `/todos/count`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
