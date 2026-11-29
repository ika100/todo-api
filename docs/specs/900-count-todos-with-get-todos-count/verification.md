# Verification — 900 Count the todos with GET /todos/count

**Commit:** e1e00ba · **Base:** 9be4c90 · **Trace:** 2/2 criteria named by tests (`tests/test_todos_count.py`), none missing

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/repository.py:50`, `src/todo_api/todos/router.py:51` | creates three todos, asserts `200`, `content-type` starts with `application/json`, decoded body `== {"count": 3}` (exact, no extra keys) |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_count_route_does_not_shadow_patch`, `::test_count_route_does_not_shadow_delete` | `src/todo_api/todos/router.py:51` (declared before `/{todo_id}` at :57 and :73; `parse_id` at :60/:75 gives `404 todo_not_found`, `router.py:31`) | empty table gives `200 {"count": 0}`; `PATCH {"done": true}` and `DELETE` on `/todos/count` assert `404` with the full `todo_not_found` body and that the existing todo is unchanged / not deleted. "Existing endpoints do not change": the diff adds only the new route and function; `tests/test_todos_api.py` and `tests/test_todos_title_patch.py` are untouched and pass in `devbox run ci` |

## Non-goals

No filtering, paging or query-parameter handling was added; no other endpoint changed (`router.py` diff is the new handler only). No gitops, configuration, schema or migration change (`SCHEMA_SQL` untouched, no `pyproject.toml`, `Dockerfile`, CI or `docs/env-vars.md` change). No template-owned layout change. ✔

## Deviations from the plan

- `tests/conftest.py` changed (commit e1e00ba, autouse `_clean_process_state` fixture that cancels leftover `db._background_tasks` and runs `gc.collect()` around every test) but is in no task's `files`, and the plan says the acceptance tests use the existing harness. Acceptable: it is a test-harness fix for a flaky unrelated unreachable-DB test, it changes no assertion and no acceptance test (`cplat spec test-diff`: no change), and the feature tests do not depend on it. Note for follow-up: it reaches into the private `db._background_tasks` and swallows every exception; it would sit better in its own `fix/` PR.
- t1 is `done: true`; its files (`repository.py`, `router.py`, `README.md`) match the plan, including the README line and the spec 900 link.

## Contract

Matches `design.md`: `count_todos(conn: AsyncConnection) -> int` runs `SELECT count(*) FROM todos` and raises `RuntimeError` on no row (`repository.py:50-55`); `@router.get("/count")` returns `JSONResponse({"count": n})` through `app.state.db.run`, so the `503 unavailable` path is the shared one (`router.py:51-54`). No special case for `count` in `patch_todo` or `delete_todo`. ✔

**Result:** pass

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
