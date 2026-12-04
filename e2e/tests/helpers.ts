import { expect, type Page } from '@playwright/test';

/** Cells of one AG Grid column, identified by its col-id (= the API field name). */
export function columnCells(page: Page, colId: string) {
  return page.locator(`[role="gridcell"][col-id="${colId}"]`);
}

/** Wait until the grid finished loading (AG Grid's loading overlay is gone). */
export async function waitForGrid(page: Page) {
  await expect(page.locator('.ag-overlay-loading-center')).toHaveCount(0);
  await expect(columnCells(page, 'id').first()).toBeVisible();
}

/** Open the "+ Add filter" popover and pick a filter by its label. */
export async function openFilter(page: Page, label: string) {
  await page.getByRole('button', { name: '+ Add filter' }).click();
  await page.getByLabel('Filter', { exact: true }).selectOption({ label });
}
