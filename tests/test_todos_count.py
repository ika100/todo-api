"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_three_todos(client: TestClient):  # AC-900.1
    for t in ("a", "b", "c"):
        create(client, t)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_route_other_methods_stay_not_found(client: TestClient):  # AC-900.3
    todo = create(client, "keep me")
    patched = client.patch("/todos/count", json={"done": True})
    assert patched.status_code == 404, patched.text
    assert patched.json() == NOT_FOUND
    deleted = client.delete("/todos/count")
    assert deleted.status_code == 404, deleted.text
    assert deleted.json() == NOT_FOUND
    assert client.get("/todos").json() == [todo]
    # existing endpoints on a real id behave as before
    done = client.patch(f"/todos/{todo['id']}", json={"done": True})
    assert done.status_code == 200, done.text
    assert done.json() == {**todo, "done": True}
    removed = client.delete(f"/todos/{todo['id']}")
    assert removed.status_code == 204
    assert removed.content == b""
    assert client.get("/todos").json() == []
