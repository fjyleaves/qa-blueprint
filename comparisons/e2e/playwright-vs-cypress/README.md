# Playwright vs Cypress — Order Lifecycle

Same scenario, two tools. Use this as a reference when choosing a tool
for a new project, or when evaluating migration cost.

**Scenario:** Create an order, transition it through the full lifecycle
(created → processing → completed), and verify the terminal state blocks
further transitions.

**Files:**
- [`playwright.spec.ts`](playwright.spec.ts) — Playwright implementation
- [`cypress.spec.ts`](cypress.spec.ts) — Cypress implementation (reference only, not wired into CI)

---

## Side-by-side: key syntax differences

| | Playwright | Cypress |
|---|---|---|
| HTTP requests | `request` fixture (injected) | `cy.request()` (global command) |
| Async model | `async/await` (standard Promises) | Command queue (custom chaining) |
| Error responses | Default — any status code | Requires `failOnStatusCode: false` |
| Assertions | `expect(val).toBe()` | `expect(val).to.eq()` (Chai) |
| Chaining | Sequential `await` calls | `.then()` chains on `cy.*` |
| Teardown | `test.afterEach` with `await` | `afterEach` with `cy.*` commands |

---

## Tradeoff analysis

### Async model

Playwright uses native `async/await`. Each step is a plain Promise — readable,
debuggable with standard tools, and easy to refactor.

Cypress uses a custom command queue. Commands are enqueued and executed later,
which means you cannot use standard `async/await` or early returns inside a
`cy.*` chain. The `.then()` chaining is workable but less familiar and harder
to follow when steps branch.

**Winner for API-only tests:** Playwright. The Cypress chain in
`cypress.spec.ts` is noticeably harder to read for the same logic.

### Error response handling

Playwright treats all HTTP responses as valid by default — you assert on the
status code yourself. Cypress throws on non-2xx by default, requiring
`failOnStatusCode: false` for every negative test. In a test suite with many
error scenario tests (like this SUT), that adds noise.

**Winner:** Playwright.

### Browser testing (if the SUT had a UI)

Cypress has a stronger story here: interactive test runner, time-travel
debugging, and a more mature ecosystem of browser automation plugins. Playwright
has caught up significantly (codegen, trace viewer), but Cypress still has an
edge for teams new to browser testing.

**Winner (browser UI):** Cypress, marginally.

### Parallelisation

Playwright: built-in parallel workers, no extra setup.
Cypress: requires Cypress Cloud (paid) for parallelisation across machines.
Local parallelisation is possible but limited.

**Winner:** Playwright for open-source projects.

### CI integration

Both integrate cleanly with GitHub Actions. Playwright's `webServer` option
auto-starts the SUT before tests — Cypress requires a separate process or
plugin. See [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)
for the working Playwright CI setup.

**Winner:** Playwright for backend-only SUTs.

---

## When to choose each

**Choose Playwright if:**
- Your SUT is an API with no frontend (this project)
- You need parallelisation without paying for a cloud service
- Your team is comfortable with TypeScript and Promises

**Choose Cypress if:**
- You have a significant browser UI component to test
- Your team is new to E2E testing and values the interactive debugger
- You already use it and migration cost is not justified
