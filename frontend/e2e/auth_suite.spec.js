import { test, expect } from '@playwright/test';

test.describe('Tiffin Complete Authentication Flow Verification', () => {
  // Test 1: Customer Login & Dashboard
  test('Auth-1: Customer Login -> Home Dashboard', async ({ page }) => {
    await page.goto('http://127.0.0.1:5173/login');
    await expect(page.locator('h1')).toContainText('Welcome to Tiffin');

    // Fill customer login
    await page.fill('input[type="email"]', 'customer.priya@bitemint.local');
    await page.fill('input[type="password"]', 'CustomerPass123!');
    await page.click('button[type="submit"]');

    // Verify redirected to storefront
    await page.waitForURL('http://127.0.0.1:5173/', { timeout: 10000 });
    await expect(page).toHaveURL('http://127.0.0.1:5173/');

    // Verify localStorage tokens are populated
    const token = await page.evaluate(() => localStorage.getItem('tiffin_access_token'));
    expect(token).toBeTruthy();
  });

  // Test 2: Restaurant Owner Login & Kitchen Redirect
  test('Auth-2: Restaurant Owner Login -> /restaurant/orders', async ({ page }) => {
    await page.goto('http://127.0.0.1:5173/login');
    await page.fill('input[type="email"]', 'owner.spice@bitemint.local');
    await page.fill('input[type="password"]', 'OwnerPass123!');
    await page.click('button[type="submit"]');

    await page.waitForURL(/.*restaurant/, { timeout: 10000 });
    await expect(page).toHaveURL(/.*restaurant/);
  });

  // Test 3: Delivery Partner Login & Active Trip Redirect
  test('Auth-3: Delivery Partner Login -> /delivery', async ({ page }) => {
    await page.goto('http://127.0.0.1:5173/login');
    await page.fill('input[type="email"]', 'driver.raj@bitemint.local');
    await page.fill('input[type="password"]', 'DriverPass123!');
    await page.click('button[type="submit"]');

    await page.waitForURL(/.*delivery/, { timeout: 10000 });
    await expect(page).toHaveURL(/.*delivery/);
  });

  // Test 4: Super Admin Login & Governance Redirect
  test('Auth-4: Super Admin Login -> /admin', async ({ page }) => {
    await page.goto('http://127.0.0.1:5173/login');
    await page.fill('input[type="email"]', 'admin@bitemint.local');
    await page.fill('input[type="password"]', 'AdminPass123!');
    await page.click('button[type="submit"]');

    await page.waitForURL(/.*admin/, { timeout: 10000 });
    await expect(page).toHaveURL(/.*admin/);
  });
});
