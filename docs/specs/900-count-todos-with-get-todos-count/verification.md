# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 0fe6c5d · **Base:** 40bf513 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos and asserts status `200`, `Content-Type` starts with `application/json`, body exactly `{"count": 3}`, and `count` is an `int`. The count comes from `SELECT count(*) FROM todos` through `db.run` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | the autouse `_fresh_database` fixture (`tests/conftest.py:74`) drops the table before each test, so the database starts empty. The test asserts `200` and the exact body `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_todo_not_found`, `::test_delete_count_is_todo_not_found` | `src/todo_api/todos/router.py:57` (`patch_todo`), `src/todo_api/todos/router.py:73` (`delete_todo`), both via `parse_id`, then `_not_found` | asserts `404`, `todo_not_found`, the exact message and the exact body `NOT_FOUND`, and checks that the existing todo is unchanged. The build adds only a `GET /count` route. Existing endpoints are unchanged in the diff, and their tests in `tests/test_todos_api.py` are untouched and pass |

## Non-goals

- No filtering, paging or query parameters were added, and no other endpoint changed: the router diff adds only the `GET /count` handler. ✔
- No gitops, configuration or schema change: the count reads the existing `todos` table. ✔
- No template-owned layout change (this is an API service). ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock went from 4.2.4 to 4.3.0 (commit 0fe6c5d) to fix the audit CVEs that made `devbox run ci` red. Acceptable as a security fix with no runtime effect on the feature. Minor note: the lockfile header `revision` dropped from 5 to 3, probably because a different uv version wrote the file. This is harmless but worth a look at review time.
- The `docs/specs/900-*/spec.md`, `design.md` and `plan.md` changes are pipeline artefacts: a status change to `building`, the design and the plan. Acceptable.
- t1 is marked `done: true`. Its handler is named `get_todo_count`, as the plan allows.

## Contract

Matches `design.md`: `GET /todos/count` returns `200 {"count": <int>}` as `application/json`. The 503 path is inherited because the call goes through `request.app.state.db.run` (`router.py:42`). `PATCH`/`DELETE /todos/count` still reach the `/{todo_id}` handlers. ✔

## Unresolved test-review findings

None. The test review reported 0 findings.

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
