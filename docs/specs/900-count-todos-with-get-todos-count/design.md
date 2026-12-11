# Design — 900 Count the todos with GET /todos/count

## Decisions

- The count is a `SELECT count(*) FROM todos` in the repository, run through the existing `app.state.db.run` (same deadline and `503 unavailable` handling as every other route); no listing and counting in Python, since that would rebuild the cost the endpoint saves (AC-900.1, AC-900.2).
- Only a `GET /count` route is added to the `/todos` router. `PATCH /todos/count` and `DELETE /todos/count` keep matching the existing `/{todo_id}` routes: `"count"` fails `parse_id`, so they answer `404 todo_not_found` unchanged (AC-900.3). Starlette prefers a full (path + method) match over a partial one, so the new GET route does not turn them into `405`, whatever the route order. No change to `validation.py` or to the PATCH/DELETE handlers.
- No ADR: a feature-local route.

## Modules

| Module | Responsibility | New / changed |
|---|---|---|
| `src/todo_api/todos/repository.py` | `async def count_todos(conn: AsyncConnection) -> int` | changed |
| `src/todo_api/todos/router.py` | `GET /todos/count` handler | changed |

## Contract

`GET /todos/count` → `200`, `Content-Type: application/json`, body `{"count": <int >= 0>}`; exactly one key, an integer (not a string) (AC-900.1, AC-900.2).

- Database unreachable: `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`, as for the other routes.
- Query parameters are ignored (no filtering, non-goal).
- `PATCH /todos/count` (any body that `parse_patch` accepts, e.g. `{"done": true}`) and `DELETE /todos/count` → `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}` (AC-900.3). A PATCH body that `parse_patch` rejects keeps its existing `422` (body validated before the id, unchanged).
- All other endpoints unchanged.

Pseudocode:

```python
@router.get("/count")
async def count_todos(request: Request) -> JSONResponse:
    n = await request.app.state.db.run(repository.count_todos)
    return JSONResponse({"count": n})
```

## Data

No schema change; reads the existing `todos` table.
