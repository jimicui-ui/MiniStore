// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('Cashier Login', () => {
  test('login page shows title and form', async ({ page }) => {
    await page.goto('/login');
    await expect(page.getByRole('heading', { name: /ministore cashier/i })).toBeVisible();
    await expect(page.getByText(/sign in to start/i)).toBeVisible();
    await expect(page.getByLabel(/email or username/i)).toBeVisible();
    await expect(page.getByLabel(/password/i)).toBeVisible();
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible();
  });

  test('invalid credentials show error', async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel(/email or username/i).fill('wrong@example.com');
    await page.getByLabel(/password/i).fill('wrong');
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page.getByText(/invalid|error|failed/i).first()).toBeVisible({ timeout: 10000 });
  });

  test('valid login redirects to POS', async ({ page }) => {
    const email = process.env.CASHIER_EMAIL || 'tt@ministore.com';
    const password = process.env.CASHIER_PASSWORD || 'tt123456';
    await page.goto('/login');
    await page.getByLabel(/email or username/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/pos/, { timeout: 15000 });
    await expect(page.getByText(/pos|cart|order/i).first()).toBeVisible({ timeout: 10000 });
  });
});
