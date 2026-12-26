import { defineConfig } from '@playwright/test'

const port = 8123
const baseURL = `http://127.0.0.1:${String(port)}`

export default defineConfig({
  testDir: 'e2e',
  outputDir: '../test-results/playwright',
  reporter: [['list'], ['html', { outputFolder: '../test-results/report', open: 'never' }]],
  forbidOnly: Boolean(process.env['CI']),
  use: {
    baseURL,
    // Galaxy Tab A9+, landscape.
    viewport: { width: 1340, height: 800 },
    hasTouch: true,
    // Traces are slow to record, so only GitHub Actions keeps them, and only for failures.
    trace: process.env['GITHUB_ACTIONS'] ? 'retain-on-failure' : 'off',
  },
  projects: [{ name: 'tablet', use: { browserName: 'chromium' } }],
  webServer: {
    // The real service on a fresh test database, serving the built app (`make e2e` builds it).
    command: `uv run python -m backend.testing.with_database gunicorn backend.config.wsgi --bind 127.0.0.1:${String(port)}`,
    cwd: '..',
    url: `${baseURL}/api/health`,
    reuseExistingServer: false,
    gracefulShutdown: { signal: 'SIGTERM', timeout: 10_000 },
  },
})
