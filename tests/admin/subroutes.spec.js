// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('Admin sub-routes smoke tests', () => {
  test.beforeEach(async ({ page }) => {
    const email = process.env.ADMIN_EMAIL || 'admin@ministore.local';
    const password = process.env.ADMIN_PASSWORD || 'admin123';
    await page.goto('/login');
    await page.getByLabel(/email/i).fill(email);
    await page.getByLabel(/password/i).fill(password);
    await page.getByRole('button', { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 });
  });

  // ---- Create / New pages (no ID) ----
  test('Products new page loads', async ({ page }) => {
    await page.goto('/products/new');
    await expect(page).toHaveURL(/\/products\/new/);
    await expect(page.getByRole('heading', { name: /create product/i })).toBeVisible({ timeout: 10000 });
  });

  test('Categories new page loads', async ({ page }) => {
    await page.goto('/categories/new');
    await expect(page).toHaveURL(/\/categories\/new/);
    await expect(page.getByRole('heading', { name: /create category/i })).toBeVisible({ timeout: 10000 });
  });

  test('Users new page loads', async ({ page }) => {
    await page.goto('/users/new');
    await expect(page).toHaveURL(/\/users\/new/);
    await expect(page.getByRole('heading', { name: /create user/i })).toBeVisible({ timeout: 10000 });
  });

  test('Discounts new page loads', async ({ page }) => {
    await page.goto('/discounts/new');
    await expect(page).toHaveURL(/\/discounts\/new/);
    await expect(page.getByRole('heading', { name: /create discount/i })).toBeVisible({ timeout: 10000 });
  });

  test('Tables new page loads', async ({ page }) => {
    await page.goto('/tables/new');
    await expect(page).toHaveURL(/\/tables\/new/);
    await expect(page.getByRole('heading', { name: /create table/i })).toBeVisible({ timeout: 10000 });
  });

  // ---- Settings sub-pages ----
  test('Store Hours page loads', async ({ page }) => {
    await page.goto('/settings/hours');
    await expect(page).toHaveURL(/\/settings\/hours/);
    await expect(page.getByRole('heading', { name: /store hours/i })).toBeVisible({ timeout: 10000 });
  });

  test('Store Branding page loads', async ({ page }) => {
    await page.goto('/settings/branding');
    await expect(page).toHaveURL(/\/settings\/branding/);
    await expect(page.getByRole('heading', { name: /store branding|branding.*theme/i })).toBeVisible({ timeout: 10000 });
  });

  // ---- Edit / Detail pages (id=1; may 404 or redirect if no data) ----
  test('Product edit page loads or redirects', async ({ page }) => {
    await page.goto('/products/1');
    await expect(page).toHaveURL(/\/products\/1$|\/products$/, { timeout: 12000 });
    const heading = page.getByRole('heading', { name: /edit product|create product/i });
    const loadingOrError = page.getByText(/loading|failed to load|not found/i);
    await expect(heading.or(loadingOrError)).toBeVisible({ timeout: 10000 });
  });

  test('Category edit page loads or redirects', async ({ page }) => {
    await page.goto('/categories/1');
    await expect(page).toHaveURL(/\/categories\/1$|\/categories$/, { timeout: 12000 });
    await expect(
      page.getByRole('heading', { name: /edit category|create category/i }).or(page.getByText(/loading|failed|not found/i))
    ).toBeVisible({ timeout: 10000 });
  });

  test('User edit page loads or redirects', async ({ page }) => {
    await page.goto('/users/1');
    await expect(page).toHaveURL(/\/users\/1$|\/users$/, { timeout: 12000 });
    await expect(
      page.getByRole('heading', { name: /edit user|create user/i }).or(page.getByText(/loading|failed|not found/i))
    ).toBeVisible({ timeout: 10000 });
  });

  test('Discount edit page loads or redirects', async ({ page }) => {
    await page.goto('/discounts/1');
    await expect(page).toHaveURL(/\/discounts\/1$|\/discounts$/, { timeout: 12000 });
    await expect(
      page.getByRole('heading', { name: /edit discount|create discount/i }).or(page.getByText(/loading|failed|not found/i))
    ).toBeVisible({ timeout: 10000 });
  });

  test('Table edit page loads or redirects', async ({ page }) => {
    await page.goto('/tables/1');
    await expect(page).toHaveURL(/\/tables\/1$|\/tables$/, { timeout: 12000 });
    await expect(
      page.getByRole('heading', { name: /edit table|create table/i }).or(page.getByText(/loading|failed|not found/i))
    ).toBeVisible({ timeout: 10000 });
  });

  test('Order details page loads or shows not found', async ({ page }) => {
    await page.goto('/orders/1');
    await expect(page).toHaveURL(/\/orders\/1$|\/orders$/, { timeout: 12000 });
    await expect(
      page.getByText(/order\s+\S+|order not found|loading order/i)
    ).toBeVisible({ timeout: 10000 });
  });
});
