# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** c4b9edb · **Base:** c859326 · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos; asserts `200`, `Content-Type` starts with `application/json`, decoded body `== {"count": 3}`, and `count` is an `int` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `tests/test_todos_count.py::test_count_does_not_shadow_id_routes` | `src/todo_api/todos/router.py:40`; unchanged `router.py:57` (PATCH), `router.py:73` (DELETE), where `parse_id("count")` yields `None` and the handler raises `todo_not_found` (`router.py:30`) | asserts `200` `{"count": 0}` on an empty store; `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` answer `404` with the full `NOT_FOUND` body (`tests/test_todos_api.py:17`, code and message). "Existing endpoints do not change": the diff does not touch the existing handlers, and the unchanged `tests/test_todos_api.py` suite passes (`devbox run ci` green) |

## Non-goals

No filtering, paging or change to the other endpoints; no gitops, config or schema change. No template-owned files touched. ✔

## Deviations from the plan

None. Only the files in t1's `files` (`repository.py`, `router.py`) changed in `src/`, plus the acceptance test and spec docs. t1 is `done: true`. Matches the plan notes: one query (`SELECT count(*) FROM todos`, raises `RuntimeError` if no row), one handler via `request.app.state.db.run`.

## Contract

Matches `design.md`: `200` `{"count": <int>}` with exactly one key; the count is computed in SQL, not by loading the rows; the 503 path is inherited through `db.run`; PATCH/DELETE `/todos/count` → `404` `todo_not_found`. ✔

## Mutation check (report only)

2 of 4 mutants tested in 91 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
