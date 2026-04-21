"""
Data models and state machine rules for the Order SUT.

State transitions:
              ┌──► completed
  created ──► processing ──► failed
     │              │
     └──────────────┴──► cancelled
"""

from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class OrderStatus(str, Enum):
    CREATED = "created"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# Defines which transitions are legal from each state.
# Terminal states map to empty sets — no further transitions allowed.
VALID_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.CREATED: {OrderStatus.PROCESSING, OrderStatus.CANCELLED},
    OrderStatus.PROCESSING: {OrderStatus.COMPLETED, OrderStatus.FAILED, OrderStatus.CANCELLED},
    OrderStatus.COMPLETED: set(),
    OrderStatus.FAILED: set(),
    OrderStatus.CANCELLED: set(),
}


class Order(BaseModel):
    id: str
    title: str
    status: OrderStatus
    created_at: datetime
    updated_at: datetime


class OrderCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be blank")
        return v


class StatusUpdate(BaseModel):
    status: OrderStatus
