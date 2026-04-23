# Anti-pattern: Testing internals instead of behavior

## The bad code

```python
def test_order_is_stored(client):
    client.post("/orders", json={"title": "Restock A"})

    # Reaches into the application's internal store to verify the result.
    from src.app import _orders
    assert len(_orders) == 1
    assert list(_orders.values())[0].title == "Restock A"
```

## What's wrong

This test imports and inspects `_orders`, a private implementation detail of the application. It asserts on the internal data structure rather than the observable API behavior.

**Problems:**

1. **Breaks on refactoring.** If the storage moves to a database, Redis, or even just gets renamed, the test breaks — even if the API contract is unchanged and everything still works correctly.

2. **Tests the wrong thing.** The job of this test is to verify that `POST /orders` works. Whether the result is stored in a dict, a database, or a file is irrelevant. What matters is that a subsequent `GET /orders/{id}` returns the correct data.

3. **Gives false confidence.** The test can pass even if the API response is wrong (wrong status code, missing fields, serialization bug) because it never checks the response.

## The fix

```python
def test_order_is_stored(client):
    create_res = client.post("/orders", json={"title": "Restock A"})
    assert create_res.status_code == 201

    order_id = create_res.json()["id"]

    # Verify through the public API — the only contract that matters.
    get_res = client.get(f"/orders/{order_id}")
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Restock A"
```

## Why this works

The test now only interacts with the API surface. It verifies that the system behaves correctly from the outside — which is exactly what a real client would care about. Internal storage can change freely without touching this test.

**Rule of thumb:** If your test imports from `src.app` for anything other than `app` itself, you're probably testing internals.
