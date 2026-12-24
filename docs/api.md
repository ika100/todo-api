# API

All errors have the shape `{"error": {"code": "<code>", "message": "<text>"}}`. When the database cannot be reached, every `/todos` endpoint answers `503 {"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}`.

A todo is `{"id": "<uuid>", "title": "<text>", "done": <bool>, "created_at": "<UTC timestamp, e.g. 2026-01-31T12:00:00.000Z>"}`.

## GET /todos

Lists todos.

- Request: no body.
- `200`: JSON array of todos.
- `503 unavailable`: database unavailable.

## GET /todos/count

Returns how many todos exist.

- Request: no body and no parameters; query parameters are ignored.
- `200`, `Content-Type: application/json`: `{"count": <n>}`, where `n` is a non-negative integer and `count` is the only key. With three todos the body is `{"count": 3}`; with none it is `{"count": 0}`, also before any todo was ever created.
- `503 unavailable`: database unavailable, same as `GET /todos`.
- `PATCH /todos/count` and `DELETE /todos/count` are not count operations: `count` is not a todo id, so both answer `404 todo_not_found`, like any unknown id.

<!-- covers: AC-900.1, AC-900.2, AC-900.3 -->

## POST /todos

Creates a todo.

- Request: JSON object `{"title": "<text>"}`. The title is trimmed and must be 1 to 200 characters.
- `201`: the created todo.
- `422 title_required`: title missing, null or blank.
- `422 title_too_long`: more than 200 characters.
- `422 invalid_request`: body is not a JSON object, or the title is not a string.
- `503 unavailable`: database unavailable.

## PATCH /todos/{id}

Changes a todo's title and/or done state.

- Request: JSON object with `title` (as for `POST /todos`) and/or `done` (boolean); at least one is required.
- `200`: the updated todo.
- `404 todo_not_found`: the id is not a UUID or no such todo exists.
- `422 invalid_request`, `422 title_required`, `422 title_too_long`: invalid body.
- `503 unavailable`: database unavailable.

## DELETE /todos/{id}

Deletes a todo.

- Request: no body.
- `204`: deleted, empty body.
- `404 todo_not_found`: the id is not a UUID or no such todo exists.
- `503 unavailable`: database unavailable.
