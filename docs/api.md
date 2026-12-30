# API

Errors use one body shape: `{"error": {"code": "<code>", "message": "<text>"}}`. Any endpoint answers `503 unavailable` (`Todos are unavailable, please try again`) when the database cannot be reached.

## GET /todos

Lists all todos.

- Response `200`: a JSON array of todos, each `{"id", "title", "done", "created_at"}`.
- Errors: `503 unavailable`.

## GET /todos/count

Returns how many todos exist.

- Request: no body and no query parameters; unknown query parameters are ignored.
- Response `200`, `Content-Type: application/json`: `{"count": <integer >= 0>}`. Three todos give `{"count": 3}`; no todos give `{"count": 0}`.
- Errors: `503 unavailable`.
- `/todos/count` is a fixed path, not a todo id. `PATCH /todos/count` and `DELETE /todos/count` answer `404` with `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, as for any unknown id. A `PATCH` with an invalid body still answers `422 invalid_request`.

<!-- covers: AC-900.1, AC-900.2, AC-900.3 -->

## POST /todos

Creates a todo.

- Request: `{"title": "<text>"}`. The title is trimmed and must be 1 to 200 characters.
- Response `201`: the created todo.
- Errors: `422 title_required`, `422 title_too_long`, `422 invalid_request`, `503 unavailable`.

## PATCH /todos/{id}

Changes a todo's title and/or done state.

- Request: a JSON object with `title` (string) and/or `done` (boolean).
- Response `200`: the updated todo.
- Errors: `404 todo_not_found` (unknown or malformed id), `422 invalid_request`, `422 title_required`, `422 title_too_long`, `503 unavailable`.

## DELETE /todos/{id}

Deletes a todo.

- Response `204` with no body.
- Errors: `404 todo_not_found` (unknown or malformed id), `503 unavailable`.
