"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        create(client, title)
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
    assert r.json() == {"count": 0}


def _assert_not_found(resp) -> None:
    assert resp.status_code == 404, resp.text
    assert resp.json() == {
        "error": {"code": "todo_not_found", "message": "This todo no longer exists"}
    }


def test_count_patch_is_not_found(client: TestClient):  # AC-900.3
    create(client, "a")
    _assert_not_found(client.patch("/todos/count", json={"done": True}))
    assert len(client.get("/todos").json()) == 1


def test_count_delete_is_not_found(client: TestClient):  # AC-900.3
    create(client, "a")
    _assert_not_found(client.delete("/todos/count"))
    assert len(client.get("/todos").json()) == 1
