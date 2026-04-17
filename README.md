# qa-blueprint

A working QA reference project — engineering templates, anti-patterns, and tool comparisons, all tested against the same application.

## What's inside

### [src/](src/)
The system under test (SUT): a FastAPI application simulating order/task state transitions.

### [tests/](tests/)
Tests written against the SUT.

| Directory | Stack | Coverage |
|-----------|-------|----------|
| [tests/api/](tests/api/) | Python + pytest + httpx | API layer |
| [tests/e2e/](tests/e2e/) | TypeScript + Playwright | End-to-end flows |

### [anti-patterns/](anti-patterns/)
Real examples of bad test code — what's wrong, why it matters, and how to fix it.

### [comparisons/](comparisons/)
Same scenario, different tools. Starting with Playwright vs Cypress.

### [docs/](docs/)
Test strategy and decision records for this project.

## Philosophy

This repo is built in phases. The SUT stays the same; the testing approach evolves.

- **Phase 1** — Traditional testing done right (pytest + Playwright)
- **Phase 2** — AI-augmented testing (LLM-assisted generation and analysis)
- **Phase 3** — AI-native tools (Applitools, Mabl, Testim) compared against Phase 1

Mixed stack is intentional: use the best tool for each layer, not the same language everywhere.
