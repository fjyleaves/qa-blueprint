"""
FastAPI application — Order state machine SUT.

Endpoints:
  POST   /orders                   create a new order
  GET    /orders                   list all orders
  GET    /orders/{id}              get a single order
  PATCH  /orders/{id}/status       transition order status
  DELETE /orders                   delete all orders (test teardown only)
"""

import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from .models import Order, OrderCreate, OrderStatus, StatusUpdate, VALID_TRANSITIONS

app = FastAPI(
    title="Order State Machine",
    description="System under test for qa-blueprint. Simulates order/task state transitions.",
    version="1.0.0",
)

# In-memory store — intentionally simple, no persistence needed for testing.
_orders: dict[str, Order] = {}


@app.post("/orders", response_model=Order, status_code=201)
def create_order(body: OrderCreate) -> Order:
    """Create a new order. Initial status is always 'created'."""
    now = datetime.now(timezone.utc)
    order = Order(
        id=str(uuid.uuid4()),
        title=body.title,
        status=OrderStatus.CREATED,
        created_at=now,
        updated_at=now,
    )
    _orders[order.id] = order
    return order


@app.get("/orders", response_model=list[Order])
def list_orders() -> list[Order]:
    """Return all orders."""
    return list(_orders.values())


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: str) -> Order:
    """Get a single order by ID."""
    order = _orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.delete("/orders", status_code=204)
def reset_orders() -> None:
    """Delete all orders. Intended for test teardown only."""
    _orders.clear()


@app.patch("/orders/{order_id}/status", response_model=Order)
def update_status(order_id: str, body: StatusUpdate) -> Order:
    """
    Transition an order to a new status.

    Returns 404 if the order does not exist.
    Returns 409 if the transition is not allowed by the state machine.
    """
    order = _orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Fail loudly if a new OrderStatus was added without updating VALID_TRANSITIONS.
    if order.status not in VALID_TRANSITIONS:
        raise HTTPException(status_code=500, detail=f"Unhandled order status: {order.status}")

    allowed = VALID_TRANSITIONS[order.status]
    if body.status not in allowed:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot transition from '{order.status}' to '{body.status}'",
        )

    order.status = body.status
    order.updated_at = datetime.now(timezone.utc)
    return order
