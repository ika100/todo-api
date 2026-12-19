"""Acceptance tests for spec 900 (GET /todos/count). Each test names its criterion AC-900.n."""

from __future__ import annotations

from fastapi.testclient import TestClient
from test_todos_api import NOT_FOUND, assert_error, create


def test_count_three_todos(client: TestClient):  # AC-900.1
    for t in ("one", "two", "three"):
        create(client, t)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    body = r.json()
    assert body == {"count": 3}
    assert type(body["count"]) is int


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    body = r.json()
    assert body == {"count": 0}
    assert type(body["count"]) is int


def test_patch_count_is_todo_not_found(client: TestClient):  # AC-900.3
    keep = create(client)
    r = client.patch("/todos/count", json={"done": True})
    assert_error(r, 404, "todo_not_found", "This todo no longer exists")
    assert r.json() == NOT_FOUND
    assert client.get("/todos").json() == [keep]


def test_delete_count_is_todo_not_found(client: TestClient):  # AC-900.3
    keep = create(client)
    r = client.delete("/todos/count")
    assert_error(r, 404, "todo_not_found", "This todo no longer exists")
    assert r.json() == NOT_FOUND
    assert client.get("/todos").json() == [keep]
