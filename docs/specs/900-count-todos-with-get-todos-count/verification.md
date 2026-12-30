# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 94f5f1f · **Base:** ec0f3e1 · **Trace:** 3/3 criteria named by tests

Test results come from the orchestrator's run summary; the reviewer read the tests and the code and ran nothing.

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos`, `::test_count_includes_done_todos`, `::test_count_ignores_query_string` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status 200, the JSON content type and the exact body `{"count": 3}` |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_count_after_delete_is_zero` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status 200 and the exact body `{"count": 0}`; the table is dropped before each test (`tests/conftest.py:74`) |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `::test_delete_count_is_not_found`, `::test_patch_count_invalid_body_is_still_422` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73`, `src/todo_api/todos/validation.py:67` | asserts 404 with the exact `todo_not_found` body and an unchanged list; the existing handlers and existing test cases are not in the diff |

## Non-goals

No filtering, paging, or gitops, configuration or schema change was added; the other endpoints are untouched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 to 4.3.0 (commit 94f5f1f). Acceptable: a security fix for the `audit` gate, no other package changed.
- The same commit lowers the `uv.lock` format `revision` from 5 to 3, which suggests an older uv wrote the file. Acceptable: no other entry changed; a newer uv may raise it again.

Task t1 is marked `done`; its other files match the plan.

## Contract

The success response and the 404 and 422 answers match `design.md`. The count route goes through `app.state.db.run` like the other todo routes, so it shares their `503` handling (`src/todo_api/errors.py:51`); no test covers the 503 on this route, and no criterion asks for it. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).

## Docs

Docs check: ok (README.md, docs/api.md); covers AC-900.1, AC-900.2, AC-900.3, none missing.

| Criterion | Docs |
|---|---|
| AC-900.1 | docs/api.md "GET /todos/count" |
| AC-900.2 | docs/api.md "GET /todos/count" |
| AC-900.3 | docs/api.md "GET /todos/count" |

The entries for GET /todos, POST /todos, PATCH /todos/{id} and DELETE /todos/{id} were checked against `src/todo_api/todos/router.py`, `validation.py`, `errors.py` and `db.py`. They match: status codes, error codes, trimming, the 1 to 200 length rule, body-before-id order, 404 for non-UUID ids, and 503 on database failure or deadline.
