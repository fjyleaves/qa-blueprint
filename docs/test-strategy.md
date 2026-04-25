# Test Strategy — qa-blueprint

> Based on the [small-team test strategy template](https://github.com/fjyleaves/ai-qa-playbook/blob/main/small-team/test-strategy-template.md) from ai-qa-playbook.

---

## Project context

- **Project:** qa-blueprint — QA reference implementation (engineering templates, anti-patterns, tool comparisons)
- **Team size:** 1, QA coverage: dev-only
- **Release cadence:** on-demand (public reference repo, no SLA)
- **Stack:** FastAPI (Python 3.10) · pytest + httpx · TypeScript + Playwright · GitHub Actions

---

## Risk assessment

This is a reference project, not a production system. "Risk" here means: a bug that would mislead someone learning from this repo — wrong patterns presented as correct, or tests that pass but shouldn't.

| Area | Risk level | Why |
|------|-----------|-----|
| State machine transition rules | High | Core logic of the SUT; wrong transitions would make all tests meaningless |
| Test isolation (fixture cleanup) | High | Leaking state between tests produces false passes — the worst kind of bug in a QA blueprint |
| CI pipeline correctness | High | A broken CI that shows green is worse than no CI |
| Anti-pattern examples | Medium | Bad code must actually be bad; fixes must actually fix the problem |
| Tool comparison accuracy | Medium | Incorrect Cypress/Playwright claims damage credibility |

**Rule:** High-risk areas get automated regression tests. Medium-risk gets manual review on change.

---

## Test scope

### In scope
- All API endpoints of the SUT (`POST`, `GET`, `PATCH`, `DELETE /orders`)
- State machine: all valid transitions, all illegal transitions, terminal state enforcement
- Input validation: empty title, whitespace-only title, missing fields
- E2E flow: complete order lifecycle as an external client
- CI: both jobs must pass on every push to main

### Out of scope
- Performance / load testing (SUT uses in-memory store, not representative)
- Security testing (no auth layer, out of scope for this blueprint)
- Persistence / data recovery (no database)
- Browser UI testing (SUT has no frontend; Playwright is used for API E2E only)

---

## Test layers

| Layer | Tool | Trigger | Location |
|-------|------|---------|----------|
| API (component) | pytest + httpx | Every commit (CI) | `tests/api/` |
| E2E (full flow) | Playwright + Chromium | Every commit (CI) | `tests/e2e/` |
| Manual exploratory | — | On new feature addition | — |

**Ratio for this project:** ~80% API / ~20% E2E. No unit layer because the SUT has no business logic worth unit-testing separately from the API — the state machine rules are simple enough to test through the API directly.

No frontend means E2E here means "full API flow from external client", not browser automation.

---

## Automation criteria

Automate a test if ALL of these are true:
- It covers a high-risk area (state machine, isolation, CI)
- It will be run on every commit
- The assertion is deterministic (no timing, no external dependencies)

Don't automate:
- Manual review of anti-pattern docs (content correctness, not logic)
- Tool comparison analysis (judgment call, not a pass/fail assertion)

---

## Definition of done (testing)

A change to the SUT or tests is ready to merge when:
- [ ] API tests cover the new/changed behaviour (happy path + error cases)
- [ ] E2E test still passes end-to-end
- [ ] CI is green on the PR branch
- [ ] If state machine rules changed: `VALID_TRANSITIONS` and the state diagram in `models.py` are both updated

---

## Triage rules

| Priority | Definition | Response |
|----------|-----------|----------|
| P1 | CI broken, or tests pass when they shouldn't | Fix immediately before any other work |
| P2 | Test covers wrong thing, anti-pattern example is incorrect | Fix in same session |
| P3 | Minor doc issue, style inconsistency | Backlog |
