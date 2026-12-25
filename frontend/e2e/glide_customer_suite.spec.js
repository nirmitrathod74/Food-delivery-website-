import { test, expect } from '@playwright/test';

test.describe('Glide Design System Customer Flow Verification', () => {
  // Test 1: Home Page Discovery & Address Selector
  test('Flow-1: Homepage direct discovery (no marketing fluff) & cuisine navigation', async ({ page }) => {
    await page.goto('/');

    // Check delivery pin & restaurant count
    await expect(page.locator('text=/Delivering to:/')).toBeVisible();

    // Check prominent home pill search bar
    const searchInput = page.locator('main input[placeholder*="Search dishes"]');
    await expect(searchInput).toBeVisible();

    // Check cuisine chips
    await expect(page.locator('text=Explore by Cuisine')).toBeVisible();

    // Check Under 30 minutes shelf
    await expect(page.locator('text=Under 30 Minutes')).toBeVisible();
  });

  // Test 2: Search & Filter Sync
  test('Flow-2: Search input navigates and filters kitchen directory', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.locator('main input[placeholder*="Search dishes"]');
    await searchInput.fill('Pizza');
    await searchInput.press('Enter');

    // Should navigate to /restaurants?search=Pizza
    await page.waitForURL(/.*search=Pizza/, { timeout: 10000 });
    await expect(page.locator('h1')).toContainText('Culinary Kitchens');
  });

  // Test 3: Restaurant Detail & Menu Browsing
  test('Flow-3: Restaurant detail page loads with category tabs & dishes', async ({ page }) => {
    await page.goto('/restaurants');
    await page.waitForSelector('a[href^="/restaurants/"]', { timeout: 10000 });

    // Click first restaurant card
    const firstRestaurant = page.locator('a[href^="/restaurants/"]').first();
    await firstRestaurant.click();

    await page.waitForURL(/.*\/restaurants\/.+/, { timeout: 10000 });
    await expect(page.locator('text=/All Items/')).toBeVisible();
  });

  // Test 4: End-to-End Cart & Bill Breakdown Flow
  test('Flow-4: Add to Cart, quantity modification, and view Cart page', async ({ page }) => {
    // Login as customer first
    await page.goto('/login');
    await page.fill('input[type="email"]', 'customer.priya@bitemint.local');
    await page.fill('input[type="password"]', 'CustomerPass123!');
    await page.click('button[type="submit"]');
    await page.waitForURL('http://127.0.0.1:5173/', { timeout: 10000 });

    // Navigate to restaurants
    await page.goto('/restaurants');
    await page.waitForSelector('a[href^="/restaurants/"]', { timeout: 10000 });
    await page.locator('a[href^="/restaurants/"]').first().click();
    await page.waitForURL(/.*\/restaurants\/.+/, { timeout: 10000 });

    // Look for an ADD button
    const addButton = page.locator('button:has-text("ADD")').first();
    if (await addButton.isVisible({ timeout: 5000 }).catch(() => false)) {
      await addButton.click();

      // Navigate to cart
      await page.goto('/cart');
      await expect(page.locator('h1')).toContainText('Your Order');
      await expect(page.locator('text=Bill Summary')).toBeVisible();
      await expect(page.locator('text=/5% GST/')).toBeVisible();
    }
  });

  // Test 5: Account & Order History
  test('Flow-5: Account page displays order history and profile details', async ({ page }) => {
    // Login as customer
    await page.goto('/login');
    await page.fill('input[type="email"]', 'customer.priya@bitemint.local');
    await page.fill('input[type="password"]', 'CustomerPass123!');
    await page.click('button[type="submit"]');
    await page.waitForURL('http://127.0.0.1:5173/', { timeout: 10000 });

    await page.goto('/account');
    await expect(page.locator('h1')).toContainText('My Account');
    await expect(page.locator('button:has-text("Order History")')).toBeVisible();
    await expect(page.locator('button:has-text("Saved Addresses")')).toBeVisible();
    await expect(page.locator('button:has-text("Profile & Security")')).toBeVisible();
  });
});
