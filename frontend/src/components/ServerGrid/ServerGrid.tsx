import type { ColDef, SortChangedEvent } from 'ag-grid-community';
import { AgGridReact } from 'ag-grid-react';
import type { Sort, SortOrder } from '../../api/types';
import { gridTheme } from '../../gridTheme';

const DEFAULT_COL_DEF: ColDef = {
  flex: 1,
  minWidth: 120,
  sortable: true,
  sortingOrder: ['asc', 'desc'], // no "unsorted" third state
  // The server already sorted the rows. Returning 0 ("equal") for every pair tells AG Grid
  // to keep that order instead of re-sorting the current page in the browser.
  comparator: () => 0,
};

interface ServerGridProps<Row> {
  rows: Row[];
  columns: ColDef<Row>[]; // define these OUTSIDE your component so they keep their identity
  loading: boolean;
  /** Called when the user clicks a column header. `null` = no sort selected. */
  onSortChange: (sort: Sort | null) => void;
}

/**
 * AG Grid used as a pure DISPLAY component: it shows one page of rows that the server has
 * already filtered, sorted and paginated. Header clicks only *report* the new sort;
 * the page fetches new data and passes it back in as `rows`.
 * (A generic component: <ServerGrid<Product> ...> is type-checked against Product.)
 */
export function ServerGrid<Row>({ rows, columns, loading, onSortChange }: ServerGridProps<Row>) {
  function handleSortChanged(event: SortChangedEvent<Row>) {
    const sorted = event.api.getColumnState().find((column) => column.sort);
    onSortChange(sorted ? { sortBy: sorted.colId, sortOrder: sorted.sort as SortOrder } : null);
  }

  return (
    <AgGridReact<Row>
      theme={gridTheme}
      rowData={rows}
      columnDefs={columns}
      defaultColDef={DEFAULT_COL_DEF}
      loading={loading}
      suppressMultiSort
      onSortChanged={handleSortChanged}
    />
  );
}
