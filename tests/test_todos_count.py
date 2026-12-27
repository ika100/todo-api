"""Acceptance tests for spec 900: count todos through GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_three_todos(client: TestClient):  # AC-900.1
    """AC-900.1: three todos give 200 and {"count": 3} as JSON."""
    for title in ("a", "b", "c"):
        create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_follows_changes(client: TestClient):  # AC-900.1
    """AC-900.1: the count is the number of rows, so a delete lowers it."""
    a = create(client, "a")
    create(client, "b")
    assert client.get("/todos/count").json() == {"count": 2}
    assert client.delete(f"/todos/{a['id']}").status_code == 204
    assert client.get("/todos/count").json() == {"count": 1}


def test_count_no_todos(client: TestClient):  # AC-900.2
    """AC-900.2: no todos give 200 and {"count": 0}."""
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_route_patch_valid_body_is_404(client: TestClient):  # AC-900.3
    """AC-900.3 guard: PATCH /todos/count answers todo_not_found."""
    create(client, "a")
    r = client.patch("/todos/count", json={"done": True})
    assert r.status_code == 404, r.text
    assert r.json() == NOT_FOUND
    assert [t["done"] for t in client.get("/todos").json()] == [False]


def test_count_route_delete_is_404(client: TestClient):  # AC-900.3
    """AC-900.3 guard: DELETE /todos/count answers todo_not_found."""
    create(client, "a")
    r = client.delete("/todos/count")
    assert r.status_code == 404, r.text
    assert r.json() == NOT_FOUND
    assert len(client.get("/todos").json()) == 1


def test_count_route_patch_invalid_body_is_422_first(client: TestClient):  # AC-900.3
    """AC-900.3 guard: an invalid PATCH body still answers 422 invalid_request."""
    r = client.patch("/todos/count", json={"done": "x"})
    assert r.status_code == 422, r.text
    assert r.json()["error"]["code"] == "invalid_request"
