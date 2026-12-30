# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** c6fb435 · **Base:** 8007266 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status, content type and the exact body on a real Postgres with a fresh table |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status and the exact body `{"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `tests/test_todos_count.py::test_delete_count_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73`, `src/todo_api/todos/validation.py:67` | asserts 404 and the exact `todo_not_found` body; the existing handlers and the existing API tests have no diff |

Test results are taken from the build's run summary; the reviewer read the tests and did not run them.

## Non-goals

No filtering, paging, gitops, configuration or schema change was added, and no other endpoint changed. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0, a security patch for the `audit` gate; acceptable, no other package changed.
- The same commit lowers the `uv.lock` format `revision` from 5 to 3, which suggests that a different uv version wrote the file; acceptable, no other lock entry changed.

`tests/test_todos_count.py` is the acceptance test file of the build, not a task file. Task t1 is done.

## Contract

Matches `design.md`: the count runs in the database through `Database.run`, the route is GET only, and `count` gets no special case. ✔

## Mutation check (report only)

0 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

No mutant was tested: the acceptance tests alone used the time budget (spec 152, report only).

## Docs

Docs check: ok, commit 53532ef. Files: `README.md`, `docs/api.md`.

| Criterion | Docs block |
|---|---|
| AC-900.1 | `docs/api.md` GET /todos/count (three todos give `{"count": 3}`) |
| AC-900.2 | `docs/api.md` GET /todos/count (no todos give `{"count": 0}`) |
| AC-900.3 | `docs/api.md` PATCH and DELETE entries (`/todos/count` answers 404 `todo_not_found`) |

The entries for `GET /todos`, `POST /todos`, `PATCH /todos/{id}` and `DELETE /todos/{id}` were checked against `src/todo_api/todos/router.py`, `validation.py` and `errors.py`: statuses, error codes, the body-before-id order and the 404 message match the code. The criteria of specs 001 and 002 were not read.
