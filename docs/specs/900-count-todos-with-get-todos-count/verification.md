# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 50e70bc · **Base:** a2479be · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos, asserts `200`, `content-type` starts with `application/json`, body exactly `{"count": 3}`, `count` is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_patch_count_is_unknown_id`, `::test_delete_count_is_unknown_id` | `src/todo_api/todos/router.py:40` (GET only); `router.py:57-62`, `router.py:73-77` unchanged | empty DB (per-test drop in `tests/conftest.py:75`) gives `{"count": 0}`; PATCH with `{"done": true}` and DELETE on `/todos/count` assert `404` and the full `todo_not_found` body, which equals `_not_found()` with `MSG_TODO_NOT_FOUND` (`src/todo_api/errors.py:16`), i.e. the same as any unknown id. "Existing endpoints do not change": diff touches no existing handler; existing suite green |

## Non-goals

No filtering, paging or query parameters; no change to other endpoints, no gitops, configuration or schema change. No template-owned files touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: `filelock` 4.2.4 -> 4.3.0 by `cplat deps patch` to clear audit CVEs (lock `revision` 5 -> 3 rewritten by the tool). Acceptable: security gate fix, no runtime behaviour change for the feature.
- Spec status `approved` -> `building` and changelog line: pipeline bookkeeping. Acceptable.
- Task t1 has `done: true`; implementation matches the plan notes (count via `SELECT count(*)`, GET-only route, PATCH/DELETE handlers and `parse_id` untouched).

## Contract

Matches `design.md`: `GET /todos/count` returns `200` JSON `{"count": <int>}` through `request.app.state.db.run`, so the existing `503 unavailable` mapping applies; `PATCH`/`DELETE /todos/count` fall through to `/{todo_id}` and return `404 todo_not_found`. ✔

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
