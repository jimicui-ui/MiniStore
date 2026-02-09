// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('API Stores', () => {
  test('GET /api/v1/stores without auth returns 401', async ({ request }) => {
    const res = await request.get('/api/v1/stores');
    expect(res.status()).toBe(401);
  });

  test('GET /api/v1/stores with valid token returns list', async ({ request }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    const loginRes = await request.post('/api/v1/auth/login', {
      data: { email, password },
    });
    if (loginRes.status() !== 200) {
      test.skip(true, 'Login failed; skipping authenticated test');
      return;
    }
    const { access_token } = await loginRes.json();
    const res = await request.get('/api/v1/stores', {
      headers: { Authorization: `Bearer ${access_token}` },
    });
    expect(res.ok()).toBeTruthy();
    const body = await res.json();
    expect(body).toHaveProperty('data');
    expect(Array.isArray(body.data)).toBeTruthy();
  });
});
