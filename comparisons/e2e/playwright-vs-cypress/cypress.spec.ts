/**
 * Scenario: Order lifecycle (created → processing → completed)
 * Tool: Cypress
 *
 * Companion file: playwright.spec.ts (same scenario, different tool)
 * See README.md for a side-by-side comparison and tradeoff analysis.
 *
 * NOTE: This file is for comparison purposes only. To run it, install Cypress
 * and configure baseUrl in cypress.config.ts.
 */

const BASE = 'http://localhost:8000';

describe('order lifecycle: created → processing → completed', () => {
  afterEach(() => {
    // Reset state after each test.
    cy.request('DELETE', `${BASE}/orders`).its('status').should('eq', 204);
  });

  it('completes the full lifecycle and blocks terminal transitions', () => {
    // Create
    cy.request('POST', `${BASE}/orders`, { title: 'Ship container #A1042' })
      .then((res) => {
        expect(res.status).to.eq(201);
        expect(res.body.status).to.eq('created');
        return res.body.id;
      })
      // Transition: created → processing
      .then((id) => {
        cy.request('PATCH', `${BASE}/orders/${id}/status`, { status: 'processing' })
          .then((res) => {
            expect(res.status).to.eq(200);
            expect(res.body.status).to.eq('processing');
          });
        return id;
      })
      // Transition: processing → completed
      .then((id) => {
        cy.request('PATCH', `${BASE}/orders/${id}/status`, { status: 'completed' })
          .then((res) => {
            expect(res.status).to.eq(200);
            expect(res.body.status).to.eq('completed');
          });
        return id;
      })
      // Terminal state: no further transitions allowed
      .then((id) => {
        cy.request({
          method: 'PATCH',
          url: `${BASE}/orders/${id}/status`,
          body: { status: 'cancelled' },
          failOnStatusCode: false,
        }).its('status').should('eq', 409);
      });
  });
});
