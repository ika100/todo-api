# API

All bodies are JSON. Errors have the shape `{"error": {"code": "...", "message": "..."}}`. Every todo route answers `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable or past the operation deadline.

A todo is `{"id": "<uuid>", "title": "...", "done": false, "created_at": "2026-01-01T12:00:00.000Z"}`.

## GET /todos

Lists todos.

- Request: no parameters.
- Response: `200` with a JSON array of todos.

## GET /todos/count

Counts todos, done and not done.

- Request: no parameters; a query string or body is ignored.
- Response: `200`, `Content-Type: application/json`, body exactly `{"count": <integer >= 0>}`. Three todos give `{"count": 3}`, none give `{"count": 0}`.
- Errors: `503 unavailable` as described above.

`PATCH /todos/count` and `DELETE /todos/count` are not count operations: `count` is not a todo id, so they answer `404 {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, as for any unknown id. An invalid `PATCH` body is still `422`, because the body is checked before the id.

<!-- covers: AC-900.1, AC-900.2, AC-900.3 -->

## POST /todos

Creates a todo.

- Request: `{"title": "..."}`. The title is trimmed and must be 1 to 200 characters.
- Response: `201` with the created todo.
- Errors: `422 title_required` (missing, null or blank title), `422 title_too_long` (over 200 characters), `422 invalid_request` (body is not a JSON object, or the title is not a string).

## PATCH /todos/{id}

Changes a todo's title and/or done state.

- Request: `{"title": "..."}` and/or `{"done": true|false}`; at least one field is required. `done` must be a boolean. The title follows the rules of `POST /todos`.
- Response: `200` with the updated todo.
- Errors: `422 invalid_request`, `422 title_required`, `422 title_too_long` for a bad body (checked first); `404 todo_not_found` when the id is not a todo or not a UUID.

## DELETE /todos/{id}

Deletes a todo.

- Request: no body.
- Response: `204` with no body.
- Errors: `404 todo_not_found` when the id is not a todo or not a UUID.
