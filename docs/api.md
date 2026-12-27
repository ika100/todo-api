# API

## GET /todos/count

Returns the number of todos.

Request: no query parameters, no body.

Responses:

- `200`, `Content-Type: application/json`, body `{"count": 3}`. `count` is an integer >= 0 (`{"count": 0}` when there are no todos); no other fields. <!-- covers: AC-900.1, AC-900.2 -->

Errors:

- `503` `{"error": {"code": "unavailable", "message": "Todos are unavailable, please try again"}}` when the database cannot be reached in time.

Example:

```bash
curl -i http://localhost:8080/todos/count
```

## PATCH /todos/count and DELETE /todos/count

`count` is not a todo id. Both methods (`PATCH` with a valid body) answer `404` `{"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}`, exactly as for any unknown id. Other endpoints are unchanged. <!-- covers: AC-900.3 -->
