# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** a7f4ecf · **Base:** 51cbb3b · **Trace:** 3/3 criteria named by tests

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | creates three todos (each asserted `201`), asserts `200`, `content-type` starting `application/json`, decoded body `== {"count": 3}`; count from `SELECT count(*)` as designed |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | per-test `DROP TABLE` (`tests/conftest.py:74`) gives an empty database; asserts `200` and body `== {"count": 0}` |
| AC-900.3 | met | `tests/test_todos_count.py::test_count_route_other_methods_not_found`; existing endpoints: `tests/test_todos_api.py` (unchanged) | `src/todo_api/todos/router.py:57-62`, `:73-77` (unchanged; `parse_id("count")` returns `None`) | PATCH with `{"done": true}` and DELETE each assert `404` and the exact `todo_not_found` body; no PATCH/DELETE handler added for `/count`; existing routes untouched in the diff and their suite passes |

## Non-goals

No filtering, paging, or change to the other endpoints; no schema, config or gitops change. No template-owned layout touched. ✔

## Deviations from the plan

- `uv.lock` changed but is in no task's `files`: filelock 4.2.4 -> 4.3.0 from `cplat deps patch` to clear the audit gate (CVE fix). Acceptable: a security patch needed for `devbox run ci`, no new dependency. Side note: the lock's `revision` header went from 5 to 3 (written by a different uv version); harmless to resolution, worth a look if lockfile churn appears in later PRs.
- `docs/specs/900-.../{spec,design,plan}.md`: pipeline bookkeeping (status `building`, changelog line, design and plan added). Acceptable.
- Task t1: `done: true`, files match the diff.

## Contract

Matches `design.md`: `GET /todos/count` -> `200`, `application/json`, `{"count": n}` with no other fields; a static route on the `/todos` router; counting via `SELECT count(*)` in the repository with a `RuntimeError` on a missing row, as the plan says. ✔

## Mutation check (report only)

2 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

2 of 2 mutants of the changed code were caught by the acceptance tests (100 %; spec 152, report only).
