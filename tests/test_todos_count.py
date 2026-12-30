"""Acceptance tests for spec 900: count todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient

NOT_FOUND = ("todo_not_found", "This todo no longer exists")


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def assert_not_found(resp) -> None:
    assert resp.status_code == 404, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    body = resp.json()
    assert set(body) == {"error"}
    assert body["error"] == {"code": NOT_FOUND[0], "message": NOT_FOUND[1]}


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
        create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_includes_done_todos(client: TestClient):  # AC-900.1
    a = create(client, "a")
    create(client, "b")
    create(client, "c")
    assert client.patch(f"/todos/{a['id']}", json={"done": True}).status_code == 200
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 3}


def test_count_ignores_query_string(client: TestClient):  # AC-900.1
    create(client, "a")
    r = client.get("/todos/count", params={"done": "true", "title": "zzz"})
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 1}


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_after_delete_is_zero(client: TestClient):  # AC-900.2
    todo = create(client, "a")
    assert client.delete(f"/todos/{todo['id']}").status_code == 204
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 0}


def test_patch_count_is_not_found(client: TestClient):  # AC-900.3
    todo = create(client, "a")
    assert_not_found(client.patch("/todos/count", json={"done": True}))
    assert client.get("/todos").json() == [todo]


def test_delete_count_is_not_found(client: TestClient):  # AC-900.3
    todo = create(client, "a")
    assert_not_found(client.delete("/todos/count"))
    assert client.get("/todos").json() == [todo]


def test_patch_count_invalid_body_is_still_422(client: TestClient):  # AC-900.3
    r = client.patch("/todos/count", json={"done": "x"})
    assert r.status_code == 422, r.text
    assert r.json()["error"]["code"] == "invalid_request"
