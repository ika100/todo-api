"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        assert client.post("/todos", json={"title": title}).status_code == 201
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"count": 3}


def test_count_no_todos(client: TestClient):  # AC-900.2
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"count": 0}


def test_patch_count_is_todo_not_found(client: TestClient):  # AC-900.3
    resp = client.patch("/todos/count", json={"done": True})
    assert resp.status_code == 404, resp.text
    assert resp.json() == NOT_FOUND


def test_delete_count_is_todo_not_found(client: TestClient):  # AC-900.3
    resp = client.delete("/todos/count")
    assert resp.status_code == 404, resp.text
    assert resp.json() == NOT_FOUND
