// @ts-check
const { test, expect } = require('@playwright/test');

function loginAsBOH(page) {
  return async () => {
    const email = process.env.BOH_EMAIL || 'tt@ministore.com';
    const password = process.env.BOH_PASSWORD || 'tt123456';
    await page.goto('/login');
    await page.getByLabel(/email or username/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/queue/, { timeout: 15000 });
  };
}

test.describe('BOH page smoke and UI/UX', () => {
  test.beforeEach(async ({ page }) => {
    await loginAsBOH(page)();
  });

  test('Prep Queue page loads and shows header', async ({ page }) => {
    await page.goto('/queue');
    await expect(page).toHaveURL(/\/queue/);
    await expect(page.getByRole('heading', { name: /prep queue/i })).toBeVisible({ timeout: 10000 });
    await expect(page.getByRole('link', { name: /my orders/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /settings/i })).toBeVisible();
    await expect(page.getByRole('button', { name: /refresh/i })).toBeVisible();
  });

  test('Prep Queue shows last updated time', async ({ page }) => {
    await page.goto('/queue');
    await expect(page.getByText(/updated\s+\d|last updated/i)).toBeVisible({ timeout: 10000 });
  });

  test('Prep Queue shows filters', async ({ page }) => {
    await page.goto('/queue');
    await expect(page.getByText(/status/i).first()).toBeVisible({ timeout: 10000 });
    await expect(page.getByText(/prep station/i)).toBeVisible();
    await expect(page.locator('label').filter({ hasText: 'Assigned' })).toBeVisible();
    await expect(page.getByText(/order type/i)).toBeVisible();
  });

  test('Prep Queue empty state shows Retry when no orders', async ({ page }) => {
    await page.goto('/queue');
    await expect(page.getByRole('heading', { name: /prep queue/i })).toBeVisible({ timeout: 10000 });
    const emptyMsg = page.getByText(/no orders to prepare/i);
    const retryBtn = page.getByRole('button', { name: /retry/i });
    if (await emptyMsg.isVisible().catch(() => false)) {
      await expect(retryBtn).toBeVisible();
    }
  });

  test('My Orders page loads', async ({ page }) => {
    await page.goto('/my-orders');
    await expect(page).toHaveURL(/\/my-orders/);
    await expect(page.getByRole('heading', { name: 'My Orders' })).toBeVisible({ timeout: 10000 });
  });

  test('Settings page loads and shows sections', async ({ page }) => {
    await page.goto('/settings');
    await expect(page).toHaveURL(/\/settings/);
    await expect(page.getByRole('heading', { name: /settings/i })).toBeVisible({ timeout: 10000 });
    await expect(page.getByText(/language/i)).toBeVisible();
    await expect(page.getByText(/play sound when new orders/i)).toBeVisible();
  });

  test('Refresh button on Prep Queue is clickable', async ({ page }) => {
    await page.goto('/queue');
    const refreshBtn = page.getByRole('button', { name: /refresh/i });
    await expect(refreshBtn).toBeVisible({ timeout: 10000 });
    await refreshBtn.click();
    await expect(refreshBtn).toBeVisible();
  });

  test('Navigation: Queue -> Settings -> Queue', async ({ page }) => {
    await page.goto('/queue');
    await expect(page).toHaveURL(/\/queue/);
    await page.getByRole('link', { name: /settings/i }).click();
    await expect(page).toHaveURL(/\/settings/);
    await page.goto('/queue');
    await expect(page).toHaveURL(/\/queue/);
  });
});
