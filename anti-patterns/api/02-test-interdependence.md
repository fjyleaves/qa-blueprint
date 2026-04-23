# Anti-pattern: Test interdependence (no isolation)

## The bad code

```python
# These three tests are written to run in sequence.
# Each one assumes the previous test has already run.

def test_create_order(client):
    res = client.post("/orders", json={"title": "Order A"})
    assert res.status_code == 201
    # Stores nothing — next test will try to find this order by guessing.

def test_process_order(client):
    # Assumes exactly one order exists from the previous test.
    orders = client.get("/orders").json()
    order_id = orders[0]["id"]

    res = client.patch(f"/orders/{order_id}/status", json={"status": "processing"})
    assert res.status_code == 200

def test_complete_order(client):
    # Assumes the order is now in 'processing' state.
    orders = client.get("/orders").json()
    order_id = orders[0]["id"]

    res = client.patch(f"/orders/{order_id}/status", json={"status": "completed"})
    assert res.status_code == 200
```

## What's wrong

These tests share state across runs. Each test depends on the previous one having executed successfully and left the world in a specific condition.

**Problems:**

1. **Order-dependent.** Run them in a different order — or run any one in isolation — and they fail. `test_complete_order` alone will always fail with a 404 or state error.

2. **Failure cascades.** If `test_create_order` fails, the remaining tests fail too, but for the wrong reason. You now have two false failures obscuring one real bug.

3. **Hard to debug.** When `test_process_order` fails, you don't know if the order creation broke, the state machine broke, or the test setup broke.

4. **Not parallelisable.** Shared state prevents running tests in parallel, which slows down the suite as it grows.

## The fix

```python
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def order_id(client: TestClient) -> str:
    """Create a fresh order and return its ID."""
    res = client.post("/orders", json={"title": "Order A"})
    return res.json()["id"]

def test_create_order(client: TestClient) -> None:
    res = client.post("/orders", json={"title": "Order A"})
    assert res.status_code == 201
    assert res.json()["status"] == "created"

def test_process_order(client: TestClient, order_id: str) -> None:
    res = client.patch(f"/orders/{order_id}/status", json={"status": "processing"})
    assert res.status_code == 200
    assert res.json()["status"] == "processing"

def test_complete_order(client: TestClient, order_id: str) -> None:
    # Each test sets up its own precondition — no implicit dependency.
    client.patch(f"/orders/{order_id}/status", json={"status": "processing"})

    res = client.patch(f"/orders/{order_id}/status", json={"status": "completed"})
    assert res.status_code == 200
    assert res.json()["status"] == "completed"
```

## Why this works

Each test now owns its setup. The `client` fixture (see `conftest.py`) clears the store before each test, and the `order_id` fixture creates a fresh order for tests that need one.

A test can be run alone, in any order, or in parallel — and the result is always the same.

**Rule of thumb:** Every test must be able to run as the only test in the suite and still pass.
