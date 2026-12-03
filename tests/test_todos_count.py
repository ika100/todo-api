"""Acceptance tests for spec 900 (GET /todos/count). Each test names its criterion AC-900.n."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def _create(client: TestClient, title: str) -> None:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text


def test_count_returns_three(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        _create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_empty_is_zero(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_route_does_not_shadow_id_routes(client: TestClient):  # AC-900.2
    assert client.get("/todos/count").status_code == 200
    patch = client.patch("/todos/count", json={"done": True})
    assert patch.status_code == 404, patch.text
    assert patch.json() == NOT_FOUND
    delete = client.delete("/todos/count")
    assert delete.status_code == 404, delete.text
    assert delete.json() == NOT_FOUND


def test_count_route_keeps_id_routes_after_get_exists(client: TestClient):  # AC-900.2
    # GET must work (route exists) while PATCH/DELETE on the same path stay "unknown id".
    assert client.get("/todos/count").status_code == 200
    assert client.patch("/todos/count", json={"done": True}).json() == NOT_FOUND
    assert client.delete("/todos/count").json() == NOT_FOUND
