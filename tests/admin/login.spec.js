// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('Admin Login', () => {
  test('login page shows title and form', async ({ page }) => {
    await page.goto('/login');
    await expect(page.getByRole('heading', { name: /ministore admin/i })).toBeVisible();
    await expect(page.getByLabel(/email/i)).toBeVisible();
    await expect(page.getByLabel(/password/i)).toBeVisible();
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible();
  });

  test('invalid credentials show error', async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel(/email/i).fill('wrong@example.com');
    await page.getByLabel(/password/i).fill('wrong');
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page.getByText(/invalid|error/i).first()).toBeVisible({ timeout: 10000 });
  });

  test('valid login redirects to dashboard', async ({ page }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    await page.goto('/login');
    await page.getByLabel(/email/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
    await expect(page.getByRole('link', { name: /dashboard/i }).first()).toBeVisible({ timeout: 10000 });
  });
});
