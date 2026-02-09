// @ts-check
const { test, expect } = require('@playwright/test');

function loginAsAdmin(page) {
  return async () => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    await page.goto('/login');
    await page.getByLabel(/email/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
  };
}

test.describe('Admin critical user flows', () => {
  test('Logout redirects to login', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.getByRole('button', { name: /logout/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 5000 });
    await expect(page.getByLabel(/email/i)).toBeVisible();
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible();
  });

  test('Products list: Add Product navigates to create page', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/products');
    await expect(page.getByRole('heading', { name: /products/i })).toBeVisible({ timeout: 10000 });
    await page.getByRole('button', { name: /add product/i }).click();
    await expect(page).toHaveURL(/\/products\/new/);
    await expect(page.getByRole('heading', { name: /create product/i })).toBeVisible({ timeout: 5000 });
  });

  test('Categories list: Add Category navigates to create page', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/categories');
    await expect(page.getByRole('heading', { name: /categories/i })).toBeVisible({ timeout: 10000 });
    await page.getByRole('button', { name: /add category/i }).click();
    await expect(page).toHaveURL(/\/categories\/new/);
    await expect(page.getByRole('heading', { name: /create category/i })).toBeVisible({ timeout: 5000 });
  });

  test('Create category: form submit redirects to list and shows success', async ({ page }) => {
    await loginAsAdmin(page)();
    const uniqueName = `E2E Category ${Date.now()}`;
    await page.goto('/categories/new');
    await expect(page.getByRole('heading', { name: /create category/i })).toBeVisible({ timeout: 5000 });
    await page.getByLabel(/category name/i).fill(uniqueName);
    await page.getByRole('button', { name: /create category/i }).click();
    await expect(page).toHaveURL(/\/categories/, { timeout: 10000 });
    await expect(page.getByText(/created successfully/i)).toBeVisible({ timeout: 8000 });
    await expect(page.getByText(uniqueName).first()).toBeVisible({ timeout: 5000 });
  });

  test('Delete category modal: Cancel closes modal without deleting', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/categories');
    await expect(page.getByRole('heading', { name: /categories/i })).toBeVisible({ timeout: 10000 });
    const deleteBtn = page.getByRole('button', { name: /^delete$/i }).first();
    if (await deleteBtn.isVisible().catch(() => false)) {
      await deleteBtn.click();
      await expect(page.getByRole('heading', { name: /delete category/i }).or(page.getByText(/are you sure/i))).toBeVisible({ timeout: 3000 });
      await page.locator('.modal').getByRole('button', { name: /cancel/i }).click();
      await expect(page.getByText(/are you sure/i)).not.toBeVisible({ timeout: 2000 });
      await expect(page).toHaveURL(/\/categories/);
    } else {
      test.skip(true, 'No categories to delete (skip modal test)');
    }
  });

  test('Delete category: create then delete removes item from list', async ({ page }) => {
    await loginAsAdmin(page)();
    const uniqueName = `E2E Delete ${Date.now()}`;
    await page.goto('/categories/new');
    await page.getByLabel(/category name/i).fill(uniqueName);
    await page.getByRole('button', { name: /create category/i }).click();
    await expect(page).toHaveURL(/\/categories/, { timeout: 10000 });
    await expect(page.getByText(uniqueName)).toBeVisible({ timeout: 5000 });
    await page.locator('tr').filter({ hasText: uniqueName }).getByRole('button', { name: /^delete$/i }).click();
    await expect(page.getByText(/are you sure/i)).toBeVisible({ timeout: 3000 });
    await page.locator('.modal').getByRole('button', { name: /^delete$/i }).click();
    await expect(page.locator('.modal')).not.toBeVisible({ timeout: 5000 });
    await expect(page.locator('tbody tr').filter({ hasText: uniqueName })).toHaveCount(0);
  });

  test('Dashboard: Refresh button reloads content', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/dashboard');
    await expect(page.getByText(/total orders/i)).toBeVisible({ timeout: 15000 });
    await page.getByRole('button', { name: /refresh/i }).click();
    await expect(page.getByText(/total orders/i)).toBeVisible({ timeout: 10000 });
  });

  test('Categories: search filter input accepts value', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/categories');
    await expect(page.getByRole('heading', { name: /categories/i })).toBeVisible({ timeout: 10000 });
    await page.getByPlaceholder(/search categories/i).fill('E2E');
    await expect(page.getByPlaceholder(/search categories/i)).toHaveValue('E2E');
  });

  test('BackOfHouse: Adjust modal opens and Cancel closes without applying', async ({ page }) => {
    await loginAsAdmin(page)();
    await page.goto('/backofhouse');
    await expect(page.getByRole('heading', { name: /backofhouse|boh/i })).toBeVisible({ timeout: 10000 });
    const adjustBtn = page.getByRole('button', { name: /adjust/i }).first();
    if (await adjustBtn.isVisible().catch(() => false)) {
      await adjustBtn.click();
      await expect(page.getByRole('heading', { name: /adjust/i }).or(page.getByText(/current quantity/i))).toBeVisible({ timeout: 5000 });
      await page.getByRole('button', { name: /cancel/i }).click();
      await expect(page.getByText(/current quantity/i)).not.toBeVisible({ timeout: 2000 });
    } else {
      test.skip(true, 'No BOH items to adjust (skip modal test)');
    }
  });
});
