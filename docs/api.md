# API

All responses are JSON unless stated. Errors have the form `{"error": {"code": "...", "message": "..."}}`.

## GET /todos

Lists the todos. Responds `200` with a JSON array of todos (`id`, `title`, `done`, `created_at`). Responds `503` with code `unavailable` when the database cannot be reached in time.

## GET /todos/count

Returns how many todos exist. No query parameters and no body; unknown query parameters are ignored.

Responses:

- `200`, `Content-Type: application/json`, body `{"count": 3}`. `count` is a non-negative JSON integer, `0` when there are no todos. No other fields. <!-- covers: AC-900.1, AC-900.2 -->
- `503`, `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database is unreachable within the deadline, as for `GET /todos`.

Other methods on this path:

- `PATCH /todos/count` with a valid body (for example `{"done": true}`) and `DELETE /todos/count` answer `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, as for any unknown id. A `PATCH` body is validated first, so an invalid body gets its validation error.
- `POST /todos/count` answers `405` `{"error": {"code": "method_not_allowed", "message": "Method not allowed"}}`.

The other endpoints are unchanged by this route. <!-- covers: AC-900.3 -->

## POST /todos

Creates a todo from `{"title": "..."}` (stripped, at most 200 characters). Responds `201` with the todo. Errors: `422` `title_required`, `title_too_long` or `invalid_request`; `503` `unavailable`.

## PATCH /todos/{id}

Changes a todo with `{"title": "..."}` and/or `{"done": true|false}`. Responds `200` with the todo. Errors: `422` `invalid_request`, `title_required` or `title_too_long`; `404` `todo_not_found` for an unknown or malformed id; `503` `unavailable`.

## DELETE /todos/{id}

Deletes a todo. Responds `204` with no body. Errors: `404` `todo_not_found` for an unknown or malformed id; `503` `unavailable`.
