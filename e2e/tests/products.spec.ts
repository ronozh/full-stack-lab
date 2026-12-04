// E2E: a real browser against the running stack, seeded with `--scale small` (50 products).
import { expect, test } from '@playwright/test';
import { columnCells, openFilter, waitForGrid } from './helpers';

test.beforeEach(async ({ page }) => {
  await page.goto('/products');
  await waitForGrid(page);
});

test('home redirects to Products, which shows the first page', async ({ page }) => {
  await page.goto('/');

  await expect(page).toHaveURL(/\/products$/);
  await expect(page.getByRole('heading', { name: 'Products' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Products' })).toHaveAttribute('aria-current', 'page');
  await expect(page.getByText('Page 1 of 1 · 50 rows')).toBeVisible();
});

test('add and remove a category filter', async ({ page }) => {
  await openFilter(page, 'Category');
  const value = page.getByLabel('Value');
  await value.selectOption({ index: 1 }); // first real category (index 0 = placeholder)
  const category = await value.inputValue();
  await page.getByRole('button', { name: 'Apply' }).click();

  await expect(page.getByText(`Category: ${category}`)).toBeVisible();
  await waitForGrid(page);
  await expect(page.getByText(/Page 1 of 1 · \d+ rows/)).not.toHaveText(/ 50 rows/);
  for (const cell of await columnCells(page, 'category').all()) {
    await expect(cell).toHaveText(category);
  }

  await page.getByRole('button', { name: 'Remove Category filter' }).click();
  await expect(page.getByText('Page 1 of 1 · 50 rows')).toBeVisible();
});

test('clicking a column header sorts on the server', async ({ page }) => {
  const request = page.waitForRequest((r) => r.url().includes('sort_by=price&sort_order=desc'));
  // First click on Price sorts descending (most useful for money), second ascending.
  await page.getByRole('columnheader', { name: 'Price' }).click();
  await request;
  await waitForGrid(page);

  const prices = (await columnCells(page, 'price').allTextContents()).map((t) =>
    Number(t.replace(/[^0-9.]/g, '')),
  );
  expect(prices.length).toBeGreaterThan(5);
  expect(prices).toEqual([...prices].sort((a, b) => b - a));
});

test('changing the page size refetches with the new size', async ({ page }) => {
  const request = page.waitForRequest((r) => r.url().includes('page_size=300'));
  await page.getByLabel('Rows per page').selectOption('300');
  await request;
  await expect(page.getByText('Page 1 of 1 · 50 rows')).toBeVisible();
});
