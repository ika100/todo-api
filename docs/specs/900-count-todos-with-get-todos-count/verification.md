# Verification — 900 Count the todos with GET /todos/count

## Criteria

| AC | Verdict | Test | Code |
|---|---|---|---|
| AC-900.1 | met | tests/test_todos_count.py::test_count_three_todos (creates 3, asserts 200, JSON content type, body == {"count": 3}) | src/todo_api/todos/router.py `@router.get("/count")`, repository.py `count_todos` |
| AC-900.2 | met | tests/test_todos_count.py::test_count_no_todos (asserts 200, JSON content type, {"count": 0}) | same |
| AC-900.3 | met | tests/test_todos_count.py::test_patch_count_is_not_found, ::test_delete_count_is_not_found (404 and the exact todo_not_found body) | No PATCH/DELETE registered on /count, so the existing `/{todo_id}` routes answer 404. Existing handlers are untouched in the diff. |

## Non-goals

No filtering, paging, or change to other endpoints. The diff only adds `count_todos` and the GET route. There is no schema, gitops or config change.

## Plan

- Task t1 is `done`. Its files (repository.py, router.py) match the diff.
- uv.lock is outside the task files. It changed because of the filelock 4.2.4 to 4.3.0 bump that `cplat deps patch` made for the audit (commit 5b2c5cc). Acceptable.
- The contract matches: one `SELECT count(*)`, GET only, `JSONResponse({"count": n})`.
- There is no `ux.md`, and the spec has no UI.

## Suppressions, tightened and deferred tests, test review

None.

**Result:** pass

NOT MET: none

RESULT: pass

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
