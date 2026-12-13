# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** e649df5 · **Base:** 77ab83f · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos, asserts status `200`, `content-type` starts with `application/json`, body `== {"count": 3}` exactly |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | fresh database (autouse `_fresh_database` drops `todos`), asserts `200` and body `== {"count": 0}` exactly; `count(*)` always returns one row, so the `else 0` branch is defensive only |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_and_delete_count_are_404` | `src/todo_api/todos/router.py:57-62`, `src/todo_api/todos/router.py:73-77` (unchanged) | `PATCH` with `{"done": true}` and `DELETE` on `/todos/count` both assert `404` with the exact `todo_not_found` body and JSON content type; the existing todo is still listed unchanged by `GET /todos`. Only `GET` is registered on `/count`, so `parse_id("count")` gives `None` and the 404 comes from the existing code, with no special case. The existing suite (`tests/test_todos_api.py`, which this branch does not touch) still passes, which covers "the existing endpoints do not change" |

## Non-goals

No filtering, paging or query parameters were added, and no other endpoint changed: the router diff adds only the `GET /count` handler. No gitops, configuration, schema or template-owned layout change. ✔

## Deviations from the plan

- `uv.lock` changed (commit e649df5, `cplat deps patch`: filelock 4.2.4 -> 4.3.0 for CVEs) but is in no task's `files`. Acceptable: this is a security patch that the CI gate requires, and it does not change behaviour. The same diff also moves the lockfile header from `revision = 5` to `revision = 3`, which means the lock was rewritten by an older uv. That is harmless to resolution but worth a look in the PR.
- Spec, plan and design files changed as part of the pipeline (status `building`, plan `done: true`). Acceptable.
- t1 is the only task and is `done: true`. Its files match the diff for `src/`.
- No `ux.md`: the spec has no UI.

## Contract

Matches `design.md`. `GET /todos/count` returns `JSONResponse({"count": n})`, which gives `200` and `application/json`. `n` comes from one `SELECT count(*) FROM todos` (`repository.py:39`), not from `len(list_todos())`. The route goes through `request.app.state.db.run`, so the `503 unavailable` path is inherited. `PATCH` and `DELETE /todos/count` fall through to the `/{todo_id}` routes and return the existing 404. ✔

## Mutation check (report only)

2 of 4 mutants tested in 87 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 2 mutants of the changed code were caught by the acceptance tests (50 %; spec 152, report only).

Survived (a test that names the criterion would fail if it checked this):
- `src/todo_api/todos/repository.py:41 0 → 1`
