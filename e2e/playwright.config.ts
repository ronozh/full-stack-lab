// Playwright drives a real browser (Chromium) against the RUNNING Docker stack.
// Inside the `e2e` Compose service BASE_URL is http://frontend:5173.
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  fullyParallel: false, // tests share one seeded database; run them one at a time
  workers: 1,
  retries: 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:5173',
    trace: 'retain-on-failure', // open with: npx playwright show-trace <file>
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
});
