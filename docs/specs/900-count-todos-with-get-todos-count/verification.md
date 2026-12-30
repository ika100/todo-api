# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** 60aa171 · **Base:** 050cad2 · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos`, `tests/test_todos_count.py::test_count_includes_done_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status, content type and the exact body for three todos; done todos count too |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | asserts status and the exact body; the fixture drops the table before each test |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_patch_is_not_found`, `tests/test_todos_count.py::test_count_route_delete_is_not_found` | `src/todo_api/todos/router.py:57`, `src/todo_api/todos/router.py:73`, `src/todo_api/todos/validation.py:67` | same status and body as for unknown ids (`tests/test_todos_api.py::test_unknown_id_is_404_without_side_effects`); the existing handlers and existing acceptance tests are unchanged in the diff |

Test results come from the build's run summary; the reviewer read the tests and code and ran nothing.

## Non-goals

No filtering, paging, change to another endpoint, or gitops, configuration or schema change was added. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 (commit 60aa171), a security patch for the red `audit` gate. Acceptable: only this package's version changed. The same commit lowers the lock file's `revision` from 5 to 3, a side effect of the `uv` version that wrote it; no other entry changed.

Task t1 is `done`, and all its files changed as planned.

## Contract

Matches `design.md`: only `GET` is registered on `/todos/count`, the count is one `SELECT count(*)`, and it runs through `Database.run`. ✔ No test covers the `503` answer of the new route; `design.md` lists it as existing behaviour, and no criterion requires it.

## Mutation check (report only)

1 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 1 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).

## Docs

Docs check: ok (`README.md`, `docs/api.md`), commit 926fc65. No criterion verdict changed.

| Criterion | Documented in | Checked against |
|---|---|---|
| AC-900.1 | `docs/api.md` GET /todos/count | `router.py:40`, `repository.py:38`; body `{"count": 3}`, 200 JSON |
| AC-900.2 | `docs/api.md` GET /todos/count | same; `{"count": 0}` for an empty table |
| AC-900.3 | `docs/api.md` GET /todos/count | `router.py:57`, `router.py:73`, `validation.py:67`; 404 `todo_not_found` |

Older endpoint sections of `docs/api.md` (GET, POST, PATCH, DELETE `/todos`) match `router.py`, `validation.py`, `errors.py` and `repository.py`: statuses, error codes, the 200-character title limit, trimming, the `created_at` format and the 503 body.

Deviation: the line "`PATCH /todos/count` ... answers `404`" holds only for a valid PATCH body. `patch_todo` (`router.py:59`) parses the body before the id, so an invalid body answers `422 invalid_request`. The test (`test_count_route_patch_is_not_found`) sends a valid body. The docs do not state this order.
