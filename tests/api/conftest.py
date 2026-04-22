"""
Shared fixtures for API tests.
"""

import pytest
from fastapi.testclient import TestClient

from src.app import app, _orders


@pytest.fixture
def client() -> TestClient:
    """
    Return a TestClient with a clean in-memory store for each test.

    Clears _orders directly rather than calling DELETE /orders because
    TestClient runs in-process — there's no network layer, so reaching
    into the store is safe and faster. E2E tests (tests/e2e/) use the
    HTTP endpoint for isolation instead.
    """
    _orders.clear()
    return TestClient(app)
