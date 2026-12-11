"""Acceptance tests for spec 900: GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = ("todo_not_found", "This todo no longer exists")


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
    body = r.json()
    assert body == {"count": 3}
    assert set(body) == {"count"}
    assert type(body["count"]) is int


def test_count_ignores_query_parameters(client: TestClient):  # AC-900.1
    create(client, "a")
    create(client, "b")
    r = client.get("/todos/count", params={"done": "true", "title": "zzz", "limit": "1"})
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 2}


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def _assert_not_found(resp) -> None:
    assert resp.status_code == 404, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"error": {"code": NOT_FOUND[0], "message": NOT_FOUND[1]}}


def test_patch_count_is_not_found(client: TestClient):  # AC-900.3
    create(client, "a")
    _assert_not_found(client.patch("/todos/count", json={"done": True}))


def test_delete_count_is_not_found(client: TestClient):  # AC-900.3
    todo = create(client, "a")
    _assert_not_found(client.delete("/todos/count"))
    assert client.get("/todos").json() == [todo]
