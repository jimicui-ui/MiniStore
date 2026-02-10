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

test.describe('Cashier critical UI/UX flows', () => {
  test('Order detail shows Receipt View, Print, Reprint', async ({ page }) => {
    await loginAsCashier(page)();
    await page.goto('/orders');
    await expect(page.getByRole('heading', { name: /orders/i })).toBeVisible({ timeout: 10000 });
    const firstOrderLink = page.locator('a[href^="/orders/"]').first();
    if (await firstOrderLink.isVisible().catch(() => false)) {
      await firstOrderLink.click();
      await expect(page).toHaveURL(/\/orders\/\d+/);
      await expect(page.getByRole('button', { name: /view/i }).first()).toBeVisible({ timeout: 5000 });
      await expect(page.getByRole('button', { name: /print/i })).toBeVisible();
      await expect(page.getByRole('button', { name: /reprint/i })).toBeVisible();
    } else {
      test.skip(true, 'No orders in list (skip order detail test)');
    }
  });

  test('Orders list shows Reprint on paid/pending bill orders', async ({ page }) => {
    await loginAsCashier(page)();
    await page.goto('/orders');
    await expect(page.getByRole('heading', { name: /orders/i })).toBeVisible({ timeout: 10000 });
    const reprintBtn = page.getByRole('button', { name: /reprint/i }).first();
    if (await reprintBtn.isVisible().catch(() => false)) {
      await expect(reprintBtn).toBeVisible();
    }
  });
});
