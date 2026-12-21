"""Acceptance tests for spec 900: count todos through GET /todos/count."""

from __future__ import annotations

from conftest import drop_todos
from fastapi.testclient import TestClient

NOT_FOUND = ("todo_not_found", "This todo no longer exists")


def assert_error(resp, status: int, err: tuple[str, str]) -> None:
    code, msg = err
    assert resp.status_code == status, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    body = resp.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message"}
    assert body["error"]["code"] == code
    assert body["error"]["message"] == msg


def create(client: TestClient, title: str = "Buy milk") -> dict:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text
    return r.json()


def test_count_of_three_todos(client: TestClient):  # AC-900.1
    for t in ("a", "b", "c"):
        create(client, t)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    body = r.json()
    assert body == {"count": 3}
    assert type(body["count"]) is int


def test_count_ignores_query_parameters(client: TestClient):  # AC-900.1
    for t in ("a", "b", "c"):
        create(client, t)
    r = client.get("/todos/count", params={"done": "true", "title": "zzz"})
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 3}


def test_count_with_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 0}


def test_count_on_fresh_database_without_table(client: TestClient, postgres_url: str):  # AC-900.2
    drop_todos(postgres_url)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 0}


def test_count_follows_deletes(client: TestClient):  # AC-900.2
    todo = create(client)
    assert client.get("/todos/count").json() == {"count": 1}
    assert client.delete(f"/todos/{todo['id']}").status_code == 204
    assert client.get("/todos/count").json() == {"count": 0}


def test_patch_count_is_not_found(client: TestClient):  # AC-900.3
    todo = create(client)
    assert_error(client.patch("/todos/count", json={"done": True}), 404, NOT_FOUND)
    assert client.get("/todos").json() == [todo]


def test_delete_count_is_not_found(client: TestClient):  # AC-900.3
    todo = create(client)
    assert_error(client.delete("/todos/count"), 404, NOT_FOUND)
    assert client.get("/todos").json() == [todo]


def test_patch_count_invalid_body_keeps_422(client: TestClient):  # AC-900.3
    r = client.patch("/todos/count", json={"title": "  "})
    assert r.status_code == 422, r.text
    assert r.json()["error"]["code"] == "title_required"
