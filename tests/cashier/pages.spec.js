// @ts-check
const { test, expect } = require('@playwright/test');

function loginAsCashier(page) {
  return async () => {
    const email = process.env.CASHIER_EMAIL || 'tt@ministore.com';
    const password = process.env.CASHIER_PASSWORD || 'tt123456';
    await page.goto('/login');
    await page.getByLabel(/email or username/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/pos/, { timeout: 15000 });
  };
}

test.describe('Cashier page smoke and UI/UX', () => {
  test.beforeEach(async ({ page }) => {
    await loginAsCashier(page)();
  });

  test('POS page loads', async ({ page }) => {
    await page.goto('/pos');
    await expect(page).toHaveURL(/\/pos/);
    await expect(page.getByText(/pos|cart|order type|walk-in|dine-in|takeaway/i).first()).toBeVisible({ timeout: 10000 });
  });

  test('Pending Orders page loads and shows header', async ({ page }) => {
    await page.goto('/pending-orders');
    await expect(page).toHaveURL(/\/pending-orders/);
    await expect(page.getByRole('heading', { name: /pending orders/i })).toBeVisible({ timeout: 10000 });
    await expect(page.getByRole('button', { name: /refresh/i })).toBeVisible();
  });

  test('Pending Orders shows last updated time', async ({ page }) => {
    await page.goto('/pending-orders');
    await expect(page.getByText(/updated\s+\d|last updated/i)).toBeVisible({ timeout: 10000 });
  });

  test('Orders page loads with filters', async ({ page }) => {
    await page.goto('/orders');
    await expect(page).toHaveURL(/\/orders/);
    await expect(page.getByRole('heading', { name: /orders/i })).toBeVisible({ timeout: 10000 });
    await expect(page.getByText(/status/i).first()).toBeVisible();
    await expect(page.getByLabel(/from date/i)).toBeVisible();
    await expect(page.getByLabel(/to date/i)).toBeVisible();
  });

  test('Orders page has date range and status filter', async ({ page }) => {
    await page.goto('/orders');
    await expect(page.getByRole('heading', { name: /orders/i })).toBeVisible({ timeout: 10000 });
    const fromInput = page.getByLabel(/from date/i);
    await expect(fromInput).toBeVisible();
    await expect(fromInput).toHaveValue(/\d{4}-\d{2}-\d{2}/);
    await expect(page.getByRole('combobox', { name: /status/i }).or(page.locator('select').first())).toBeVisible();
  });

  test('Settings page loads', async ({ page }) => {
    await page.goto('/settings');
    await expect(page).toHaveURL(/\/settings/);
    await expect(page.getByRole('heading', { name: /settings/i }).or(page.getByText(/settings/i).first())).toBeVisible({ timeout: 15000 });
  });

  test('Navigation: POS -> Pending Orders -> Orders -> Settings', async ({ page }) => {
    await page.goto('/pos');
    await expect(page).toHaveURL(/\/pos/);
    await page.getByRole('link', { name: /pending orders/i }).click();
    await expect(page).toHaveURL(/\/pending-orders/);
    await page.locator('a[href="/orders"]').click();
    await expect(page).toHaveURL(/\/orders/);
    await page.getByRole('link', { name: /settings/i }).click();
    await expect(page).toHaveURL(/\/settings/);
  });
});
