// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('Admin Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    await page.goto('/login');
    await page.getByLabel(/email/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
  });

  test('dashboard shows navigation', async ({ page }) => {
    await expect(page.getByRole('link', { name: /products|dashboard|orders/i }).first()).toBeVisible({ timeout: 5000 });
  });

  test('can navigate to products', async ({ page }) => {
    await page.getByRole('link', { name: /products/i }).first().click();
    await expect(page).toHaveURL(/\/products/);
  });

  test('can navigate to orders', async ({ page }) => {
    await page.getByRole('link', { name: /orders/i }).first().click();
    await expect(page).toHaveURL(/\/orders/);
  });
});
