// Transactions use KEYSET pagination. Small seed = 2,000 transactions.
import { expect, test } from '@playwright/test';
import { columnCells, openFilter, waitForGrid } from './helpers';

const prev = (page: import('@playwright/test').Page) =>
  page.getByRole('button', { name: 'Previous page' });
const next = (page: import('@playwright/test').Page) =>
  page.getByRole('button', { name: 'Next page' });

test.beforeEach(async ({ page }) => {
  await page.goto('/transactions');
  await waitForGrid(page);
});

test('shows newest transactions first with a capped row count', async ({ page }) => {
  await expect(page.getByRole('heading', { name: 'Transactions' })).toBeVisible();
  await expect(page.getByText('2,000 rows')).toBeVisible(); // below the 10,000 cap
  await expect(page.getByText(/Page \d+ of/)).toHaveCount(0); // no page numbers with keyset
  await expect(prev(page)).toBeDisabled();

  const dates = await columnCells(page, 'created_at').allTextContents();
  expect(dates).toEqual([...dates].sort().reverse());
});

test('Next and Prev move through pages with cursors', async ({ page }) => {
  const firstId = await columnCells(page, 'id').first().textContent();

  const nextRequest = page.waitForRequest((r) => r.url().includes('direction=next'));
  await next(page).click();
  await nextRequest;
  await expect(columnCells(page, 'id').first()).not.toHaveText(firstId!);
  await expect(prev(page)).toBeEnabled();

  await prev(page).click();
  await expect(columnCells(page, 'id').first()).toHaveText(firstId!);
  await expect(prev(page)).toBeDisabled();
});

test('with 500 rows per page there are exactly 4 pages', async ({ page }) => {
  await page.getByLabel('Rows per page').selectOption('500');
  await waitForGrid(page);

  for (let i = 0; i < 3; i++) {
    await expect(next(page)).toBeEnabled();
    await next(page).click();
    await waitForGrid(page);
  }
  await expect(next(page)).toBeDisabled(); // 2,000 / 500 = 4 pages
});

test('sort by total amount on the server', async ({ page }) => {
  const request = page.waitForRequest((r) => r.url().includes('sort_by=total_amount'));
  await page.getByRole('columnheader', { name: 'Total' }).click();
  await request;
  await waitForGrid(page);

  const totals = (await columnCells(page, 'total_amount').allTextContents()).map((t) =>
    Number(t.replace(/[^0-9.]/g, '')),
  );
  expect(totals).toEqual([...totals].sort((a, b) => b - a));
});

test('filter by status resets to the first page', async ({ page }) => {
  await next(page).click();
  await waitForGrid(page);

  await openFilter(page, 'Status');
  await page.getByLabel('Value').selectOption('cancelled');
  await page.getByRole('button', { name: 'Apply' }).click();
  await waitForGrid(page);

  await expect(prev(page)).toBeDisabled(); // back on the first page
  for (const cell of await columnCells(page, 'status').all()) {
    await expect(cell).toHaveText('cancelled');
  }
  await expect(page.getByText(/^\d+ rows$/)).not.toHaveText('2,000 rows');
});
