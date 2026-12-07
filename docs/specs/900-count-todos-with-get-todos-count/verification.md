# Verification — 900 Count the todos with GET /todos/count

**Result:** pass

Base: `9e4bcc089976db7af68e601ac245527676ef1d19`..`HEAD` (branch `feature/900-count-todos-with-get-todos-count`).
Test run: `devbox run ci` green (quality, test, security); acceptance tests unchanged since the freeze (`cplat spec test-diff`: none changed).

## Criteria

| Criterion | Verdict | Tests | Code | Evidence |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40-43`, `src/todo_api/todos/repository.py:38-44` | Test creates three todos via `POST /todos`, then asserts `status_code == 200`, `content-type` starts with `application/json`, and `r.json() == {"count": 3}` (exact body, no extra fields). Route runs `SELECT count(*) FROM todos` through `app.state.db.run` and returns `JSONResponse({"count": n})`. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos`, `::test_patch_count_is_unknown_id`, `::test_delete_count_is_unknown_id`, `::test_existing_list_unchanged` | `src/todo_api/todos/router.py:40-43` (new route); `router.py` PATCH/DELETE `/{todo_id}` handlers unchanged (`parse_id("count")` -> `None` -> `_not_found()`) | Empty DB (per-test `DROP TABLE todos` in `tests/conftest.py`) -> `200 {"count": 0}`. `PATCH /todos/count` with `{"done": true}` and `DELETE /todos/count` each assert `404` with the exact body `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, the same body `_not_found()` gives any unknown id; each test first asserts `GET /todos/count` is `200 {"count": 0}`, so it cannot pass without the feature. `GET /todos` is asserted unchanged; the diff touches no other route, and the existing suite stays green. |

## Non-goals

- Filtering, paging, changes to other endpoints: none. The diff adds one route and one repository function only.
- Gitops, configuration or schema change: none. `uv.lock` changed (see deviations); this is a dependency lock, not service configuration.
- No template-owned layout (not applicable: API service).

## Plan conformance

| Item | Finding | Acceptable |
|---|---|---|
| t1 `files` | `repository.py`, `router.py` match exactly; `done: true` | yes |
| Contract (design.md) | `200`, JSON, `{"count": int}` with no other fields; DB errors go through `db.run` to the existing `503 unavailable` handler; no new error handling | yes |
| `tests/test_todos_count.py` outside task files | acceptance tests written from the criteria before the build (test-first phase) | yes |
| `uv.lock` outside task files | `filelock` 4.2.4 -> 4.3.0 via `cplat deps patch` to clear audit CVEs; all gates green. Side effect: lockfile header `revision = 5` -> `revision = 3` (written by an older uv); harmless to resolution but worth noticing | yes |
| spec.md | status `approved` -> `building` and changelog line only; criteria untouched | yes |

## Smoke findings

None. Every test in `tests/test_todos_count.py` calls `GET /todos/count` and asserts its outcome.

## Mutation check (report only)

0 of 4 mutants tested in 90 s (time budget of 90 s, `--budget`); the score covers the tested ones.

No mutant was tested: the acceptance tests alone used the time budget (spec 152, report only).
