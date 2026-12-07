"""Acceptance tests for spec 900: count the todos with GET /todos/count."""

from __future__ import annotations

from fastapi.testclient import TestClient


def create(client: TestClient, title: str) -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def assert_not_found(resp) -> None:
    assert resp.status_code == 404, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {
        "error": {"code": "todo_not_found", "message": "This todo no longer exists"}
    }


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("a", "b", "c"):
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


def test_patch_count_is_unknown_id(client: TestClient):  # AC-900.2
    counted = client.get("/todos/count")
    assert counted.status_code == 200, counted.text
    assert counted.json() == {"count": 0}
    assert_not_found(client.patch("/todos/count", json={"done": True}))


def test_delete_count_is_unknown_id(client: TestClient):  # AC-900.2
    counted = client.get("/todos/count")
    assert counted.status_code == 200, counted.text
    assert counted.json() == {"count": 0}
    assert_not_found(client.delete("/todos/count"))


def test_existing_list_unchanged(client: TestClient):  # AC-900.2
    todo = create(client, "a")
    counted = client.get("/todos/count")
    assert counted.status_code == 200, counted.text
    assert counted.json() == {"count": 1}
    assert client.get("/todos").json() == [todo]
