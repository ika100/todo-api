"""Acceptance tests for spec 900: count the todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("one", "two", "three"):
        create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_route_patch_and_delete_are_not_found(client: TestClient):  # AC-900.3
    create(client, "one")
    unknown = client.delete("/todos/00000000-0000-0000-0000-000000000000")
    patched = client.patch("/todos/count", json={"done": True})
    deleted = client.delete("/todos/count")
    for resp in (patched, deleted):
        assert resp.status_code == 404, resp.text
        assert resp.headers["content-type"].startswith("application/json")
        assert resp.json() == NOT_FOUND
        assert resp.status_code == unknown.status_code
        assert resp.json() == unknown.json()
    assert len(client.get("/todos").json()) == 1
