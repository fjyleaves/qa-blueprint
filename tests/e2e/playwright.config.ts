import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './specs',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',

  // Auto-start the FastAPI SUT before running tests.
  // Runs from the repo root so src.app resolves correctly.
  webServer: {
    command: 'python3 -m uvicorn src.app:app --port 8000',
    url: 'http://localhost:8000/docs',
    reuseExistingServer: !process.env.CI,
    cwd: '../../',
  },

  use: {
    baseURL: 'http://localhost:8000',
    trace: 'on-first-retry',
    headless: true,
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
