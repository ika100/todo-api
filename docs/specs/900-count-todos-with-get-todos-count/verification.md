# Verification — 900 Count the todos with GET /todos/count

**Result:** pass
**Commit:** c315bfc · **Base:** 6124b8f · **Trace:** 3/3 criteria named by tests (`missing: []`)

| Criterion | Verdict | Tests | Implementation | Notes |
|---|---|---|---|---|
| AC-900.1 | met | `tests/test_todos_count.py::test_count_three_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Creates three todos (each asserted `201`), then asserts `200`, `content-type` starts with `application/json`, body `== {"count": 3}` and `count` is an `int`. Count comes from `SELECT count(*) FROM todos`, as the design decides. |
| AC-900.2 | met | `tests/test_todos_count.py::test_count_no_todos` | `src/todo_api/todos/router.py:40`, `src/todo_api/todos/repository.py:38` | Asserts `200` and body `== {"count": 0}` on an empty table (also checks `application/json`). |
| AC-900.3 | met | `tests/test_todos_count.py::test_patch_count_is_not_found`, `tests/test_todos_count.py::test_delete_count_is_not_found`; unchanged endpoints: existing `tests/test_todos_api.py`, `tests/test_todos_title_patch.py` (no diff against base) | `src/todo_api/todos/router.py:57-84` (unchanged; `parse_id("count")` → `_not_found()` at :61-62 and :76-77) | `PATCH` with `{"done": true}` and `DELETE` both assert `404` and the full `todo_not_found` body. Only a `GET /count` route was added; `patch_todo`/`delete_todo`/`list_todos`/`create_todo` are untouched. Guard criterion: passes before and after the build, as intended. |

## Non-goals

- No filtering, paging or query parameters on `/todos/count`. ✔
- No change to the `/todos` endpoints' handlers or contract (`router.py` diff adds only the `GET /count` handler). ✔
- No gitops, env-var configuration or schema change. ✔
- No template-owned layout change (not a UI service). ✔
- Note: `src/todo_api/db.py` changes the outage timing of every `/todos` route (pool `timeout` 2.0 → 1.0 s, `connect_timeout` 2 → 1 s, abandoned operations cancelled and their connections closed). The response contract (503 `unavailable` within the AC-001.17 budget) is unchanged, so this is not an endpoint change in the sense of the non-goal, but it is out of scope for spec 900; see Deviations.

## Deviations from the plan

Plan task t1 lists `repository.py`, `router.py`, `README.md`; t1 is `done: true`. Files outside every task's `files`:

- `docs/specs/900-.../{spec,plan,design}.md` — pipeline artefacts (status change, plan, design). Acceptable.
- `tests/conftest.py` (commit 12ebfe7) — `postgres_url` creates and drops a private database per run when `TEST_DATABASE_URL` is shared, to stop concurrent runs locking each other. Test harness only; does not touch any acceptance-test assertion or fixture data reaching the asserted behaviour. Acceptable, out of scope for spec 900.
- `uv.lock` (commit de843fd) — `filelock` 4.2.4 → 4.3.0 for CVEs (security gate). Acceptable, out of scope. Side effect: the lock header `revision` went 5 → 3, i.e. it was re-locked with an older `uv`; harmless today, worth checking that CI and devbox use the same `uv` version.
- `src/todo_api/db.py` (commits ee1ba06, c315bfc) — fixes for the spec-001 test `test_unreachable_database_hanging` that was timing out: pool/connect timeouts bounded by `OP_DEADLINE_S`, `task.cancel()` on a missed deadline, and a `_PoolConnection` subclass overriding psycopg's `AsyncConnection.wait` to `pgconn.finish()` on cancel. Acceptable for a green CI, but it is a behaviour change in shared infrastructure that spec 900 neither asks for nor covers, and it overrides an internal psycopg method (fragile across psycopg upgrades). Recommended: call it out in the PR body or split it into its own `fix(db)` PR.

No `ux.md` (service shape). No task without `done`.

## Contract

Matches `design.md`: `GET /todos/count` → `200 {"count": <int>}` via `db.run` (503 through the existing `DatabaseUnavailable` handler); no `PATCH`/`DELETE` route for `/count`; README endpoint list updated (`README.md:26`). ✔

## Mutation check (report only)

2 of 6 mutants tested in 92 s (time budget of 90 s, `--budget`); the score covers the tested ones.

1 of 2 mutants of the changed code were caught by the acceptance tests (50 %; spec 152, report only).

Survived (a test that names the criterion would fail if it checked this):
- `src/todo_api/db.py:87 1 → 2`
