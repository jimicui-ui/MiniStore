// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('BOH Login', () => {
  test('login page shows title and form', async ({ page }) => {
    await page.goto('/login');
    await expect(page.getByRole('heading', { name: /ministore back of house/i })).toBeVisible();
    await expect(page.getByText(/sign in to manage orders/i)).toBeVisible();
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

  test('valid login redirects to prep queue', async ({ page }) => {
    const email = process.env.BOH_EMAIL || 'tt@ministore.com';
    const password = process.env.BOH_PASSWORD || 'tt123456';
    await page.goto('/login');
    await page.getByLabel(/email or username/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/queue/, { timeout: 15000 });
    await expect(page.getByRole('heading', { name: /prep queue/i })).toBeVisible({ timeout: 10000 });
  });
});
