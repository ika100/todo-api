# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** a49b33a · **Base:** 481151a · **Trace:** 2/2 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:51-54`, `src/todo_api/todos/repository.py:50-55` | Creates three todos via `POST /todos` (each asserted 201), then asserts `200`, `content-type` starting with `application/json`, parsed body `== {"count": 3}` and `count` an `int`. Handler returns `JSONResponse({"count": n})` with `n` from `SELECT count(*) FROM todos`, as the design requires. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_patch_count_is_not_found`, `::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:51` (GET only), `router.py:57-62` and `router.py:73-77` (unchanged id routes, `parse_id` -> `todo_not_found`) | Empty table gives `200` and `{"count": 0}` (int). `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` assert `404` and the exact body `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`; both first assert `GET /todos/count` is `200`, so they cannot pass without the route. "Existing endpoints do not change": the diff only adds lines to `router.py`/`repository.py`; `tests/test_todos_api.py` and `tests/test_todos_title_patch.py` are unmodified and pass in `devbox run ci`, as the design assigns. |

## Non-goals

No filtering, paging or query-parameter handling; no change to other handlers, the error module, schema, migrations, configuration or gitops. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 (commit a49b33a, `cplat deps patch` for CVEs, needed for the `security` gate). Acceptable. The lockfile header `revision` also went from 5 to 3 (probably a different uv version wrote the file). This is harmless, but a reviewer may want to confirm it.
- `docs/specs/900-.../spec.md` status changed to `building`, and `design.md`/`plan.md` were added: these are pipeline documents. Acceptable.
- All plan tasks done (t1 `done: true`). No `ux.md` (service, no UI).

## Contract

Matches `design.md`: `count_todos(conn) -> int` with SQL count, `@router.get("/count")` only, declared after `list_todos`/`create_todo` and before the `/{todo_id}` routes, runs through `Database.run`. README endpoint line added as planned. ✔

## Mutation check (report only)

2 of 4 mutants tested in 89 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
