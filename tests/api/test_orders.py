"""
API tests for POST /orders, GET /orders, GET /orders/{id},
PATCH /orders/{id}/status, DELETE /orders.

Test dimensions:
  1. Happy path — response shape on creation
  2. List orders — empty store, multiple orders, insertion order preserved
  3. Delete all orders — resets store, subsequent reads return empty
  4. Business logic — invalid state transition returns 409
  5. Resource error — nonexistent order returns 404
  6. Input validation — title boundary values (255 / 256 chars)
"""

from fastapi.testclient import TestClient


# ── Test 1: Happy path ──────────────────────────────────────────────────────

def test_create_order_returns_correct_shape(client: TestClient) -> None:
    """
    POST /orders with a valid title should return 201 with all expected fields.
    created_at and updated_at must be equal on creation.
    """
    res = client.post("/orders", json={"title": "Restock warehouse A"})

    assert res.status_code == 201
    body = res.json()

    assert body["title"] == "Restock warehouse A"
    assert body["status"] == "created"
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body
    assert body["created_at"] == body["updated_at"]


# ── Test 2: List orders ─────────────────────────────────────────────────────

def test_list_orders_empty(client: TestClient) -> None:
    """GET /orders on an empty store must return an empty list, not 404 or 500."""
    res = client.get("/orders")
    assert res.status_code == 200
    assert res.json() == []


def test_list_orders_returns_all(client: TestClient) -> None:
    """GET /orders must return all created orders in insertion order."""
    titles = ["Order Alpha", "Order Beta", "Order Gamma"]
    for title in titles:
        client.post("/orders", json={"title": title})

    res = client.get("/orders")
    assert res.status_code == 200
    returned_titles = [o["title"] for o in res.json()]
    assert returned_titles == titles


# ── Test 3: Delete all orders ───────────────────────────────────────────────

def test_delete_orders_returns_204(client: TestClient) -> None:
    """DELETE /orders must return 204 with no body."""
    res = client.delete("/orders")
    assert res.status_code == 204
    assert res.content == b""


def test_delete_orders_clears_store(client: TestClient) -> None:
    """After DELETE /orders, GET /orders must return an empty list."""
    client.post("/orders", json={"title": "To be deleted"})
    assert len(client.get("/orders").json()) == 1

    client.delete("/orders")

    assert client.get("/orders").json() == []


def test_delete_orders_invalidates_existing_ids(client: TestClient) -> None:
    """After DELETE /orders, previously valid order IDs must return 404."""
    order_id = client.post("/orders", json={"title": "To be deleted"}).json()["id"]

    client.delete("/orders")

    assert client.get(f"/orders/{order_id}").status_code == 404


# ── Test 4: Business logic ──────────────────────────────────────────────────

def test_illegal_state_transition_returns_409(client: TestClient) -> None:
    """
    Jumping directly from 'created' to 'completed' violates the state machine.
    The API must return 409 (not 422 — the status value itself is valid).
    The error message should identify the rejected transition.
    """
    order_id = client.post("/orders", json={"title": "Rush order"}).json()["id"]

    res = client.patch(f"/orders/{order_id}/status", json={"status": "completed"})

    assert res.status_code == 409
    assert "created" in res.json()["detail"]
    assert "completed" in res.json()["detail"]


# ── Test 5: Resource error ──────────────────────────────────────────────────

FAKE_ID = "00000000-0000-0000-0000-000000000000"


def test_get_nonexistent_order_returns_404(client: TestClient) -> None:
    """GET on an ID that does not exist must return 404."""
    res = client.get(f"/orders/{FAKE_ID}")
    assert res.status_code == 404


def test_patch_nonexistent_order_returns_404(client: TestClient) -> None:
    """PATCH status on an ID that does not exist must return 404."""
    res = client.patch(f"/orders/{FAKE_ID}/status", json={"status": "processing"})
    assert res.status_code == 404


# ── Test 6: Input validation ─────────────────────────────────────────────────

def test_title_at_max_length_is_accepted(client: TestClient) -> None:
    """POST /orders with a 255-character title must return 201 (boundary: valid)."""
    res = client.post("/orders", json={"title": "A" * 255})
    assert res.status_code == 201


def test_title_over_max_length_is_rejected(client: TestClient) -> None:
    """POST /orders with a 256-character title must return 422 (boundary: invalid)."""
    res = client.post("/orders", json={"title": "A" * 256})
    assert res.status_code == 422


def test_empty_title_is_rejected(client: TestClient) -> None:
    """POST /orders with an empty title must return 422."""
    res = client.post("/orders", json={"title": ""})
    assert res.status_code == 422


def test_whitespace_only_title_is_rejected(client: TestClient) -> None:
    """POST /orders with a whitespace-only title must return 422."""
    res = client.post("/orders", json={"title": "   "})
    assert res.status_code == 422
