// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('API Health', () => {
  test('GET / returns API info', async ({ request }) => {
    const res = await request.get('/');
    expect(res.ok()).toBeTruthy();
    const body = await res.json();
    expect(body).toHaveProperty('message', 'MiniStore API');
    expect(body).toHaveProperty('version');
    expect(body).toHaveProperty('docs', '/docs');
  });

  test('GET /health returns healthy', async ({ request }) => {
    const res = await request.get('/health');
    expect(res.ok()).toBeTruthy();
    const body = await res.json();
    expect(body).toHaveProperty('status', 'healthy');
  });
});
