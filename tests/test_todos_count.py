"""Acceptance tests for spec 900 (GET /todos/count). Each test names its criterion AC-900.n."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

NOT_FOUND = {"error": {"code": "todo_not_found", "message": "This todo no longer exists"}}


def create(client: TestClient, title: str) -> None:
    r = client.post("/todos", json={"title": title})
    assert r.status_code == 201, r.text


def test_count_three_todos(client: TestClient):  # AC-900.1
    for title in ("one", "two", "three"):
        create(client, title)
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/json")
    assert r.json() == {"count": 3}


def test_count_no_todos(client: TestClient):  # AC-900.2
    r = client.get("/todos/count")
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 0}


def test_patch_count_is_unknown_id(client: TestClient):  # AC-900.3
    r = client.patch("/todos/count", json={"done": True})
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


def test_delete_count_is_unknown_id(client: TestClient):  # AC-900.3
    r = client.delete("/todos/count")
    assert r.status_code == 404
    assert r.json() == NOT_FOUND


@pytest.mark.parametrize("method", ["patch", "delete"])
def test_count_route_leaves_todos_untouched(client: TestClient, method: str):  # AC-900.3
    create(client, "keep")
    kwargs = {"json": {"done": True}} if method == "patch" else {}
    getattr(client, method)("/todos/count", **kwargs)
    items = client.get("/todos").json()
    assert [(i["title"], i["done"]) for i in items] == [("keep", False)]
