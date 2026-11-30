# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 03121e4 · **Base:** f07d7e5 · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos, asserts `200`, `Content-Type` `application/json` and body `== {"count": 3}` exactly; count comes from one `SELECT count(*)` via `db.run` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_count_does_not_shadow_patch`, `::test_count_does_not_shadow_delete` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/router.py:56-61`, `src/todo_api/todos/router.py:72-76` | empty table gives `200 {"count": 0}`; `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` assert `404` with the full `todo_not_found` body; each shadow test first proves the count route exists, so it cannot pass without the feature. Id routes untouched (diff adds lines only); existing tests in `tests/` green per the CI run |

## Non-goals

No filtering, paging, or change to other endpoints: the router diff adds only the `GET /count` handler (`router.py:40-42`), the repository diff only `count_todos` (`repository.py:38-43`). No gitops, configuration or schema change. No template-owned layout touched (API service). ✔

## Deviations from the plan

None. Changed source files match task t1's `files`; `tests/test_todos_count.py` is the acceptance-test file and the spec docs are the spec's own; t1 is `done: true`.

## Contract

Matches `design.md`: `GET /todos/count` returns `200` `application/json` `{"count": <int>}`; it runs through `app.state.db.run`, so it inherits the existing `503 unavailable` answer; `PATCH`/`DELETE /todos/count` answer `404 todo_not_found` unchanged; no new error codes. ✔

RESULT: pass

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
