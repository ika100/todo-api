# API

Errors share one body: `{"error": {"code": "<code>", "message": "<text>"}}`.

## GET /todos

Lists todos. Answers `200` with a JSON array of `{"id", "title", "done", "created_at"}`. If the database is unreachable or too slow, the answer is `503` with code `unavailable`.

## GET /todos/count

Counts all todos, done or not.

- Request: no parameters and no body. Query parameters are ignored.
- `200`, `Content-Type: application/json`, body exactly `{"count": <integer >= 0>}`. Three todos give `{"count": 3}`. No todos give `{"count": 0}`.
- `503` with code `unavailable` if the database is unreachable or too slow, as for `GET /todos`.

<!-- covers: AC-900.1, AC-900.2 -->

## POST /todos

Creates a todo from `{"title": "..."}`. Answers `201` with the new todo. Errors: `422` (`title_required`, `title_too_long`, `invalid_request`), `503` (`unavailable`).

## PATCH /todos/{id}

Changes a todo's title and/or done state with a body such as `{"title": "..."}` or `{"done": true}`. Answers `200` with the todo. The body is validated before the id, so an invalid body is a `422` (`invalid_request`, `title_required`, `title_too_long`). An unknown or malformed id gives `404` with code `todo_not_found` and message `This todo no longer exists`. A database failure gives `503` (`unavailable`).

`PATCH /todos/count` is not a special route. It answers like any unknown id: `404` `todo_not_found` for a valid body.

<!-- covers: AC-900.3 -->

## DELETE /todos/{id}

Deletes a todo. Answers `204` with no body. An unknown or malformed id gives `404` with code `todo_not_found`. `DELETE /todos/count` answers `404` `todo_not_found`, as for any unknown id.

<!-- covers: AC-900.3 -->
