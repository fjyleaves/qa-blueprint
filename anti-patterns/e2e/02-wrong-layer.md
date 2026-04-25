# Anti-pattern: Testing the wrong layer (E2E for unit-level coverage)

## The bad code

```typescript
// An E2E test file with 20+ tests, each checking a single field or edge case.

test('order title cannot be empty', async ({ request }) => {
  const res = await request.post('/orders', { data: { title: '' } });
  expect(res.status()).toBe(422);
});

test('order title cannot be only spaces', async ({ request }) => {
  const res = await request.post('/orders', { data: { title: '   ' } });
  expect(res.status()).toBe(422);
});

test('order title cannot exceed 255 characters', async ({ request }) => {
  const res = await request.post('/orders', { data: { title: 'x'.repeat(256) } });
  expect(res.status()).toBe(422);
});

test('order id is a uuid', async ({ request }) => {
  const res = await request.post('/orders', { data: { title: 'Test' } });
  const { id } = await res.json();
  expect(id).toMatch(/^[0-9a-f-]{36}$/);
});

// ... 16 more tests like these
```

## What's wrong

Each of these tests starts a server, makes an HTTP request, and tears down — for a
single field validation check. This work belongs in the API test layer (`tests/api/`),
not E2E.

**Problems:**

1. **Slow.** E2E tests carry setup overhead. Running 20 field-level checks through
   Playwright is 10–20× slower than running them with pytest's `TestClient`, which
   runs in-process.

2. **Fragile in the wrong places.** E2E tests fail for infrastructure reasons
   (network, server startup, port conflicts) that have nothing to do with field
   validation. A validation bug and a port conflict produce the same failure signal.

3. **Duplicate coverage with no added value.** If `tests/api/` already covers
   input validation, these E2E tests add no confidence — they test the same code
   path at higher cost.

4. **Crowds out real E2E coverage.** A test suite with 20 validation tests and
   1 flow test has its priorities inverted. E2E slots are expensive; use them for
   journeys that can only be verified end-to-end.

## The fix

Keep field-level and single-endpoint checks in `tests/api/`. Reserve E2E for
scenarios that exercise a full user journey across multiple steps.

```
tests/api/           ← input validation, single-endpoint behaviour, error codes
tests/e2e/           ← multi-step flows that reflect real usage
```

**In practice for this SUT:**

| What to test | Where |
|---|---|
| Empty title → 422 | `tests/api/` |
| Illegal transition → 409 | `tests/api/` |
| Order not found → 404 | `tests/api/` |
| Full lifecycle (created → processing → completed) | `tests/e2e/` |
| Cancellation flow mid-processing | `tests/e2e/` |

The E2E test in `tests/e2e/specs/order-lifecycle.spec.ts` deliberately does not
re-test what the API tests already cover. Its only job is to verify the journey
works end-to-end.

## Why this matters

The test pyramid exists for a reason: fast, cheap tests at the bottom; slow,
expensive tests at the top. Inverting the pyramid doesn't improve confidence —
it just makes the suite slower and harder to maintain.

**Rule of thumb:** If a test can be written identically in `tests/api/` and
`tests/e2e/`, it belongs in `tests/api/`.
