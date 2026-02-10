// @ts-check
const { defineConfig, devices } = require('@playwright/test');

const baseURLApi = process.env.BASE_URL_API || 'http://localhost:8000';
const baseURLAdmin = process.env.BASE_URL_ADMIN || 'http://localhost:3000';
const baseURLBOH = process.env.BASE_URL_BOH || 'http://localhost:3003';
const baseURLCashier = process.env.BASE_URL_CASHIER || 'http://localhost:3002';

module.exports = defineConfig({
  testDir: './',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [['html', { outputFolder: 'playwright-report', open: 'never' }], ['list']],
  use: {
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'api',
      testDir: './api',
      use: {
        baseURL: baseURLApi,
        extraHTTPHeaders: { 'Accept': 'application/json' },
      },
    },
    {
      name: 'admin',
      testDir: './admin',
      use: {
        ...devices['Desktop Chrome'],
        baseURL: baseURLAdmin,
        viewport: { width: 1280, height: 720 },
        ignoreHTTPSErrors: true,
      },
    },
    {
      name: 'boh',
      testDir: './boh',
      use: {
        ...devices['Desktop Chrome'],
        baseURL: baseURLBOH,
        viewport: { width: 1280, height: 720 },
        ignoreHTTPSErrors: true,
      },
    },
    {
      name: 'cashier',
      testDir: './cashier',
      use: {
        ...devices['Desktop Chrome'],
        baseURL: baseURLCashier,
        viewport: { width: 1280, height: 720 },
        ignoreHTTPSErrors: true,
      },
    },
  ],
});
