"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        create(client, title)
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"count": 3}


def test_count_no_todos(client: TestClient):  # AC-900.2
    resp = client.get("/todos/count")
    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"count": 0}


def test_count_route_rejects_patch_and_delete(client: TestClient):  # AC-900.3
    keep = create(client, "keep")
    patch = client.patch("/todos/count", json={"done": True})
    assert patch.status_code == 404, patch.text
    assert patch.json() == NOT_FOUND
    delete = client.delete("/todos/count")
    assert delete.status_code == 404, delete.text
    assert delete.json() == NOT_FOUND
    listed = client.get("/todos")
    assert listed.status_code == 200
    assert [t["id"] for t in listed.json()] == [keep["id"]]
