# API

All JSON responses use `Content-Type: application/json`. Errors always have the shape `{"error": {"code": "<code>", "message": "<message>"}}`.

## GET /todos

Lists all todos, oldest first.

- Request: no body.
- Responses: `200` with an array of todos (`[]` when there are none); `503 unavailable` when the database cannot be reached.

## POST /todos

Creates a todo.

- Request: JSON object with `title` (string, 1 to 200 characters after trimming).
- Responses: `201` with the new todo; `422` (`invalid_request`, `title_required`, `title_too_long`); `503 unavailable`.

## GET /todos/count

Returns how many todos exist.

- Request: no query parameters, no body.
- Responses: `200` with `{"count": <integer >= 0>}`. The body has exactly one key, `count`, a JSON integer; it is `0` when there are no todos. A database failure answers as `GET /todos` does (`503 unavailable`).

```
GET /todos/count
200 {"count": 3}
```

<!-- covers: AC-900.1, AC-900.2 -->

`/todos/count` is a fixed route and never an id. `PATCH /todos/count` and `DELETE /todos/count` answer `404` with the `todo_not_found` error, exactly like any unknown id. An invalid `PATCH` body keeps the usual validation answer.

<!-- covers: AC-900.3 -->

## PATCH /todos/{id}

Changes a todo's title and/or done state.

- Request: JSON object with `title` (string, same rules as POST) and/or `done` (boolean), at least one. An empty body or a body with neither field gives `invalid_request`.
- Responses: `200` with the updated todo; `404 todo_not_found` for an unknown or malformed id; `422` (`invalid_request`, `title_required`, `title_too_long`); `503 unavailable`.

## DELETE /todos/{id}

Deletes a todo.

- Responses: `204` with no body; `404 todo_not_found` for an unknown or malformed id; `503 unavailable`.
