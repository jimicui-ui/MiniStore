// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('API Auth', () => {
  test('POST /api/v1/auth/login with valid credentials returns tokens', async ({ request }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    const res = await request.post('/api/v1/auth/login', {
      data: { email, password },
    });
    if (res.status() === 200) {
      const body = await res.json();
      expect(body).toHaveProperty('access_token');
      expect(body).toHaveProperty('refresh_token');
      expect(body).toHaveProperty('token_type', 'bearer');
    } else {
      const body = await res.text();
      test.info().annotations.push({ type: 'auth-note', description: `Login returned ${res.status()}: ${body}. Ensure backend is running and DB has admin user (e.g. admin@ministore.local / admin123).` });
      expect(res.status(), 'Login should succeed when API and DB are configured').toBe(200);
    }
  });

  test('POST /api/v1/auth/login with invalid credentials returns 401', async ({ request }) => {
    const res = await request.post('/api/v1/auth/login', {
      data: { email: 'wrong@example.com', password: 'wrong' },
    });
    expect(res.status()).toBe(401);
  });

  test('GET /api/v1/auth/me without token returns 401', async ({ request }) => {
    const res = await request.get('/api/v1/auth/me');
    expect(res.status()).toBe(401);
  });
});
