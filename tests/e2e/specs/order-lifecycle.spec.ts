/**
 * E2E test: complete order lifecycle
 *
 * Tests a full user journey through the order state machine:
 *   created → processing → completed
 *
 * Uses Playwright's API request context — appropriate here because the SUT
 * is a backend API with no frontend. This tests the full flow as an external
 * client would experience it, distinct from the unit-level API tests in
 * tests/api/ which test individual endpoints in isolation.
 */

import { test, expect } from '@playwright/test';

test.afterEach(async ({ request }) => {
  // Reset state after each test to ensure isolation.
  const res = await request.delete('/orders');
  expect(res.status()).toBe(204);
});

test('complete order lifecycle: created → processing → completed', async ({ request }) => {
  // Step 1: Create an order
  const createRes = await request.post('/orders', {
    data: { title: 'Ship container #A1042' },
  });
  expect(createRes.status()).toBe(201);

  const order = await createRes.json();
  expect(order.title).toBe('Ship container #A1042');
  expect(order.status).toBe('created');
  expect(order.created_at).toBe(order.updated_at);

  const orderId = order.id;

  // Step 2: Start processing
  const processingRes = await request.patch(`/orders/${orderId}/status`, {
    data: { status: 'processing' },
  });
  expect(processingRes.status()).toBe(200);
  const processing = await processingRes.json();
  expect(processing.status).toBe('processing');
  expect(processing.updated_at).not.toBe(order.updated_at);

  // Step 3: Complete the order
  const completedRes = await request.patch(`/orders/${orderId}/status`, {
    data: { status: 'completed' },
  });
  expect(completedRes.status()).toBe(200);
  expect((await completedRes.json()).status).toBe('completed');

  // Step 4: Verify terminal state — no further transitions allowed
  const blockedRes = await request.patch(`/orders/${orderId}/status`, {
    data: { status: 'cancelled' },
  });
  expect(blockedRes.status()).toBe(409);

  // Step 5: Order is still retrievable and in final state
  const getRes = await request.get(`/orders/${orderId}`);
  expect(getRes.status()).toBe(200);
  expect((await getRes.json()).status).toBe('completed');
});
