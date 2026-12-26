# todo-api

REST API for todo lists (create, list, complete, delete todos)

Owned by @ika100.

## Quick start

```bash
devbox shell                  # enter the dev environment
devbox run quality            # ruff + mypy
devbox run test               # pytest with coverage (needs Docker or TEST_DATABASE_URL)
DATABASE_URL=postgresql://user:password@localhost:5432/todos \
  devbox run -- uv run uvicorn todo_api.main:app --reload --port 8080
```

`DATABASE_URL` is required (see `docs/env-vars.md`); point it at a local Postgres. Then `curl http://localhost:8080/ping`.

## Testing

`devbox run test` starts a Postgres testcontainer, so a running Docker daemon is required. Without Docker, set `TEST_DATABASE_URL` to an existing Postgres instead.

## API

- `GET /todos` list todos
- `GET /todos/count` count the todos (`{"count": n}`)
- `POST /todos` create a todo
- `PATCH /todos/{id}` change a todo's title and/or done state (`{"title": "..."}`, `{"done": true|false}`)
- `DELETE /todos/{id}` delete a todo

Details: [spec 900](docs/specs/900-count-todos-with-get-todos-count/spec.md), [spec 002](docs/specs/002-change-a-todo-s-title-through-patch/spec.md), [spec 001](docs/specs/001-todo-rest-api-list-create-mark-done-not/spec.md) and [design](docs/specs/001-todo-rest-api-list-create-mark-done-not/design.md).

## Conventions

- Config from environment variables only
- `/health` (liveness) and `/ready` (readiness) on every HTTP service
- Structured JSON logging
- `devbox run <script>` is the only sanctioned entry point for tooling

See `CLAUDE.md` for the full agent workflow and `devbox.json` for the canonical recipes.

## Deploy

| Target | Command |
|---|---|
| Staging / prod | Open a PR in the platform gitops repo or `/gitops:promote todo-api <from> <to>` |

Image: `ghcr.io/ika100/todo-api` — built and tagged automatically by CI.

<!-- docs:features -->
## Features

- Count your todos with `GET /todos/count`; the answer is `{"count": n}`, and `0` when there are none. <!-- covers: AC-900.1, AC-900.2 -->
- `/todos/count` is a fixed path, not a todo id: `PATCH` and `DELETE` on it answer `404` `todo_not_found`, and the other todo endpoints behave as before. <!-- covers: AC-900.3 -->

Full reference: [docs/api.md](docs/api.md).
<!-- /docs:features -->

<!-- docs:usage -->
## Usage

```bash
curl -i http://localhost:8080/todos/count
# HTTP/1.1 200 OK
# content-type: application/json
# {"count":3}
```
<!-- covers: AC-900.1 -->
<!-- /docs:usage -->
