/**
 * Scenario: Order lifecycle (created → processing → completed)
 * Tool: Playwright
 *
 * Companion file: cypress.spec.ts (same scenario, different tool)
 * See README.md for a side-by-side comparison and tradeoff analysis.
 */

import { test, expect } from '@playwright/test';

test.afterEach(async ({ request }) => {
  const res = await request.delete('/orders');
  expect(res.status()).toBe(204);
});

test('order lifecycle: created → processing → completed', async ({ request }) => {
  // Create
  const createRes = await request.post('/orders', {
    data: { title: 'Ship container #A1042' },
  });
  expect(createRes.status()).toBe(201);
  const { id, status } = await createRes.json();
  expect(status).toBe('created');

  // Transition: created → processing
  const processingRes = await request.patch(`/orders/${id}/status`, {
    data: { status: 'processing' },
  });
  expect(processingRes.status()).toBe(200);
  expect((await processingRes.json()).status).toBe('processing');

  // Transition: processing → completed
  const completedRes = await request.patch(`/orders/${id}/status`, {
    data: { status: 'completed' },
  });
  expect(completedRes.status()).toBe(200);
  expect((await completedRes.json()).status).toBe('completed');

  // Terminal state: no further transitions allowed
  const blockedRes = await request.patch(`/orders/${id}/status`, {
    data: { status: 'cancelled' },
  });
  expect(blockedRes.status()).toBe(409);
});
