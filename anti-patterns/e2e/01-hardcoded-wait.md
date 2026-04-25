# Anti-pattern: Hardcoded wait instead of condition polling

## The bad code

```typescript
test('order is processed after submission', async ({ request }) => {
  const res = await request.post('/orders', {
    data: { title: 'Urgent shipment' },
  });
  const orderId = (await res.json()).id;

  // Trigger processing (imagine this kicks off an async job)
  await request.patch(`/orders/${orderId}/status`, {
    data: { status: 'processing' },
  });

  // Wait 3 seconds and hope the job is done.
  await new Promise((resolve) => setTimeout(resolve, 3000));

  const result = await request.get(`/orders/${orderId}`);
  expect((await result.json()).status).toBe('completed');
});
```

## What's wrong

The `setTimeout(3000)` is a guess. It assumes 3 seconds is always enough —
but it makes the test slow when things are fast, and flaky when things are slow.

**Problems:**

1. **Flaky under load.** In a busy CI environment, 3 seconds may not be
   enough. The test passes locally and fails in CI — the hardest kind of
   failure to debug.

2. **Unnecessarily slow.** If the operation completes in 200ms, the test
   still waits 3 seconds every run. Multiply across a large suite and the
   total waste is significant.

3. **Hides the real problem.** If you need a hardcoded wait, the system
   probably lacks a mechanism to signal completion. The test is working
   around a design gap, not testing behaviour.

## The fix

Poll for the expected condition with a timeout instead of sleeping blindly.

```typescript
import { expect, type APIRequestContext } from '@playwright/test';

async function waitForStatus(
  request: APIRequestContext,
  orderId: string,
  targetStatus: string,
  timeoutMs = 5000,
): Promise<void> {
  // Playwright's expect.poll retries the assertion until it passes or times out.
  await expect
    .poll(
      async () => {
        const res = await request.get(`/orders/${orderId}`);
        return (await res.json()).status;
      },
      { timeout: timeoutMs, intervals: [200, 500, 1000] },
    )
    .toBe(targetStatus);
}

test('order is processed after submission', async ({ request }) => {
  const res = await request.post('/orders', {
    data: { title: 'Urgent shipment' },
  });
  const orderId = (await res.json()).id;

  await request.patch(`/orders/${orderId}/status`, {
    data: { status: 'processing' },
  });

  await waitForStatus(request, orderId, 'completed');
});
```

## Why this works

`expect.poll` retries the assertion at short intervals, succeeding as soon
as the condition is met and failing only after the full timeout. The test is
as fast as the system allows, and the timeout is a real safety net rather
than a guess.

**Rule of thumb:** If you see `setTimeout`, `sleep`, or `waitForTimeout`
with a fixed number, treat it as a bug. Replace it with a condition check
that has a timeout.
