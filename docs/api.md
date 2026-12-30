# API

Errors share one body: `{"error": {"code": "<code>", "message": "<text>"}}`. Any endpoint that needs the database answers `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable or too slow.

## GET /todos

Lists todos.

- Response `200`: a JSON array of todos, each `{"id", "title", "done", "created_at"}` (`created_at` is UTC, for example `2026-01-01T12:00:00.000Z`).
- Errors: `503 unavailable`.

## GET /todos/count

Counts all stored todos, done or not. Takes no parameters; a query string is ignored.

- Response `200`, `Content-Type: application/json`: `{"count": <integer >= 0>}`. With three todos the body is `{"count": 3}`; with none it is `{"count": 0}`.
- Errors: `503 unavailable`.
- `PATCH /todos/count` and `DELETE /todos/count` answer `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, as for any unknown id.

<!-- covers: AC-900.1, AC-900.2, AC-900.3 -->

## POST /todos

Creates a todo.

- Request: JSON object `{"title": "<text>"}`. The title is trimmed and must be 1 to 200 characters.
- Response `201`: the created todo.
- Errors: `422 title_required`, `422 title_too_long`, `422 invalid_request` (body is not a JSON object or the title is not a string), `503 unavailable`.

## PATCH /todos/{id}

Changes a todo's title and/or done state.

- Request: JSON object with `title` (same rules as create) and/or `done` (boolean). At least one is required.
- Response `200`: the updated todo.
- Errors: `404 todo_not_found` (unknown or malformed id), `422 title_required`, `422 title_too_long`, `422 invalid_request`, `503 unavailable`.

## DELETE /todos/{id}

Deletes a todo.

- Response `204` with no body.
- Errors: `404 todo_not_found` (unknown or malformed id), `503 unavailable`.
