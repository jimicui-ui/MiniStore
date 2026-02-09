// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('Admin page smoke tests', () => {
  test.beforeEach(async ({ page }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    await page.goto('/login');
    await page.getByLabel(/email/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
  });

  test('Dashboard page loads', async ({ page }) => {
    await page.goto('/dashboard');
    await expect(page).toHaveURL(/\/dashboard/);
    // Dashboard shows "Loading..." then stats; wait for a stat label to confirm content loaded
    await expect(page.getByText(/total orders/i)).toBeVisible({ timeout: 15000 });
  });

  test('Products page loads', async ({ page }) => {
    await page.goto('/products');
    await expect(page).toHaveURL(/\/products/);
    await expect(page.getByRole('heading', { name: /products/i })).toBeVisible({ timeout: 10000 });
  });

  test('Categories page loads', async ({ page }) => {
    await page.goto('/categories');
    await expect(page).toHaveURL(/\/categories/);
    await expect(page.getByRole('heading', { name: /categories/i })).toBeVisible({ timeout: 10000 });
  });

  test('Orders page loads', async ({ page }) => {
    await page.goto('/orders');
    await expect(page).toHaveURL(/\/orders/);
    await expect(page.getByRole('heading', { name: /orders/i })).toBeVisible({ timeout: 10000 });
  });

  test('Users page loads', async ({ page }) => {
    await page.goto('/users');
    await expect(page).toHaveURL(/\/users/);
    await expect(page.getByRole('heading', { name: /^users$/i })).toBeVisible({ timeout: 10000 });
  });

  test('Store Settings page loads', async ({ page }) => {
    await page.goto('/settings');
    await expect(page).toHaveURL(/\/settings/);
    await expect(page.getByRole('heading', { name: /store settings/i })).toBeVisible({ timeout: 10000 });
  });

  test('Discounts page loads', async ({ page }) => {
    await page.goto('/discounts');
    await expect(page).toHaveURL(/\/discounts/);
    await expect(page.getByRole('heading', { name: /discounts/i })).toBeVisible({ timeout: 10000 });
  });

  test('Tables page loads', async ({ page }) => {
    await page.goto('/tables');
    await expect(page).toHaveURL(/\/tables/);
    await expect(page.getByRole('heading', { name: /dining tables/i })).toBeVisible({ timeout: 10000 });
  });

  test('BackOfHouse page loads', async ({ page }) => {
    await page.goto('/backofhouse');
    await expect(page).toHaveURL(/\/backofhouse/);
    await expect(page.getByRole('heading', { name: /backofhouse|boh management/i })).toBeVisible({ timeout: 10000 });
  });

  test('Payments page loads', async ({ page }) => {
    await page.goto('/payments');
    await expect(page).toHaveURL(/\/payments/);
    await expect(page.getByRole('heading', { name: /payment history/i })).toBeVisible({ timeout: 10000 });
  });

  test('Reports page loads', async ({ page }) => {
    await page.goto('/reports');
    await expect(page).toHaveURL(/\/reports/);
    await expect(page.getByRole('heading', { name: /reports/i })).toBeVisible({ timeout: 10000 });
  });

  test('UI Labels page loads', async ({ page }) => {
    await page.goto('/ui-labels');
    await expect(page).toHaveURL(/\/ui-labels/);
    await expect(page.getByRole('heading', { name: /ui label translations/i })).toBeVisible({ timeout: 10000 });
  });
});
