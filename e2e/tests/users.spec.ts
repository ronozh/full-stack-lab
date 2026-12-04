import { expect, test } from '@playwright/test';
import { columnCells, openFilter, waitForGrid } from './helpers';

test.beforeEach(async ({ page }) => {
  await page.goto('/products');
  await page.getByRole('link', { name: 'Users' }).click(); // client-side navigation
  await waitForGrid(page);
});

test('navigate to Users with the left nav', async ({ page }) => {
  await expect(page).toHaveURL(/\/users$/);
  await expect(page.getByRole('heading', { name: 'Users' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Users' })).toHaveAttribute('aria-current', 'page');
  await expect(page.getByText('Page 1 of 1 · 50 rows')).toBeVisible();
});

test('filter users by tier, then clear all filters', async ({ page }) => {
  await openFilter(page, 'Tier');
  await page.getByLabel('Value').selectOption('gold');
  await page.getByRole('button', { name: 'Apply' }).click();

  await expect(page.getByText('Tier: gold')).toBeVisible();
  await waitForGrid(page);
  for (const cell of await columnCells(page, 'tier').all()) {
    await expect(cell).toHaveText('gold');
  }

  await page.getByRole('button', { name: 'Clear all' }).click();
  await expect(page.getByText('Tier: gold')).toHaveCount(0);
  await expect(page.getByText('Page 1 of 1 · 50 rows')).toBeVisible();
});

test('filter users by a created date range', async ({ page }) => {
  await openFilter(page, 'Created');
  await page.getByLabel('From').fill('2025-01-01');
  await page.getByRole('button', { name: 'Apply' }).click();

  await expect(page.getByText('Created: ≥ 2025-01-01')).toBeVisible();
  await waitForGrid(page);
  for (const text of await columnCells(page, 'created_at').allTextContents()) {
    expect(text >= '2025-01-01').toBe(true); // dates are shown as YYYY-MM-DD HH:mm
  }
});
