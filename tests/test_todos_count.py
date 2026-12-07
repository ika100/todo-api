"""Acceptance tests for spec 900: count the todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def test_count_three_todos(client: TestClient):  # AC-900.1
    """AC-900.1: three todos give 200 and {"count": 3} as JSON."""
    for title in ("one", "two", "three"):
        r = client.post("/todos", json={"title": title})
        assert r.status_code == 201, r.text
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    body = resp.json()
    assert body == {"count": 3}
    assert type(body["count"]) is int


def test_count_no_todos(client: TestClient):  # AC-900.2
    """AC-900.2: no todos give 200 and {"count": 0}."""
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    body = resp.json()
    assert body == {"count": 0}
    assert type(body["count"]) is int


def test_patch_count_is_not_found(client: TestClient):  # AC-900.2
    """AC-900.2: PATCH /todos/count is an unknown id, not the count route."""
    assert client.get("/todos/count").status_code == 200  # route exists
    resp = client.patch("/todos/count", json={"done": True})
    assert resp.status_code == 404, resp.text
    assert resp.json() == NOT_FOUND


def test_delete_count_is_not_found(client: TestClient):  # AC-900.2
    """AC-900.2: DELETE /todos/count is an unknown id, not the count route."""
    assert client.get("/todos/count").status_code == 200  # route exists
    resp = client.delete("/todos/count")
    assert resp.status_code == 404, resp.text
    assert resp.json() == NOT_FOUND
