"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

NOT_FOUND = ("todo_not_found", "This todo no longer exists")


def create(client: TestClient, title: str = "Buy milk") -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def assert_not_found(resp) -> None:
    assert resp.status_code == 404, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    body = resp.json()
    assert set(body) == {"error"}
    assert body["error"]["code"] == NOT_FOUND[0]
    assert body["error"]["message"] == NOT_FOUND[1]


def test_count_of_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}
    assert isinstance(r.json()["count"], int)
    assert not isinstance(r.json()["count"], bool)


def test_count_of_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_patch_count_is_unknown_id(client: TestClient):  # AC-900.3
    todos = [create(client, "a"), create(client, "b")]
    unknown = client.patch(f"/todos/{uuid.uuid4()}", json={"done": True})
    assert_not_found(unknown)
    r = client.patch("/todos/count", json={"done": True})
    assert_not_found(r)
    assert r.json() == unknown.json()
    assert client.get("/todos").json() == todos


def test_delete_count_is_unknown_id(client: TestClient):  # AC-900.3
    todos = [create(client, "a"), create(client, "b")]
    unknown = client.delete(f"/todos/{uuid.uuid4()}")
    assert_not_found(unknown)
    r = client.delete("/todos/count")
    assert_not_found(r)
    assert r.json() == unknown.json()
    assert client.get("/todos").json() == todos
