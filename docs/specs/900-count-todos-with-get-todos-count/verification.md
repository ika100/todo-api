# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** b91ad1e · **Base:** 98f46b2 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates 3 todos via `POST /todos`; asserts `200`, media type `application/json`, parsed body `== {"count": 3}` and an integer count |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | empty table; asserts `200` and parsed body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `tests/test_todos_count.py::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73` (unchanged; `parse_id("count")` gives `None`, so `_not_found()`) | asserts `404` and the full `todo_not_found` body for `PATCH {"done": true}` and `DELETE`; no `/count` PATCH/DELETE handler and no special case added; "existing endpoints do not change" holds by the diff (only additions in `router.py`) and the unchanged existing test files, which pass in the CI run |

## Non-goals

No filtering, paging or query-parameter handling; no change to other endpoints (the router diff only adds the `/count` handler; `repository.py` only adds `count_todos`, `SCHEMA_SQL` untouched). No gitops, configuration or schema change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: the `filelock` 4.2.4 -> 4.3.0 bump (commit b91ad1e, audit CVEs) made by `cplat deps patch` to keep the security gate green; acceptable. Note: the same change lowers the lockfile header `revision = 5` to `revision = 3`, which suggests an older `uv` rewrote the lock; harmless for resolution, but worth confirming the toolchain version.
- `docs/specs/900-.../spec.md`, `design.md`, `plan.md` changed: pipeline artefacts (status `building`, design, plan); acceptable.
- Task t1 is `done: true`; its files (`repository.py`, `router.py`, `README.md`) are the ones changed.

## Contract

Matches `design.md`: `GET /todos/count` declared before the `/{todo_id}` routes, `SELECT count(*)` through `Database.run` (so the 2.5 s deadline and `503 unavailable` mapping apply), body exactly `{"count": <int>}`; `PATCH`/`DELETE /todos/count` keep the `404 todo_not_found` path. README lists the endpoint and links spec 900 as planned. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
