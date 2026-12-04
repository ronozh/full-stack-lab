import type { ColDef, SortChangedEvent } from 'ag-grid-community';
import { AgGridReact } from 'ag-grid-react';
import { useEffect, useMemo, useState } from 'react';
import { gridTheme } from '../../gridTheme';
import { formatDateTime, formatMoney } from '../../format';
import { useFilterOptions } from '../../hooks/useFilterOptions';
import { FilterBar } from './FilterBar';
import type { FilterValues } from './filterTypes';
import type { PageSize } from './pageSizes';
import { Pagination } from './Pagination';
import styles from './ProductsPage.module.css';
import {
  fetchProducts,
  productFilterDefs,
  productFilterParams,
  type Product,
  type ProductPage,
  type ProductSortField,
} from './productsApi';

type SortOrder = 'asc' | 'desc';
interface Sort {
  sortBy: ProductSortField;
  sortOrder: SortOrder;
}
const DEFAULT_SORT: Sort = { sortBy: 'id', sortOrder: 'asc' };

// Column definitions live OUTSIDE the component: they never change, so we avoid creating a
// new array on every render (which would make AG Grid think the columns changed).
const COLUMNS: ColDef<Product>[] = [
  { field: 'id', headerName: 'ID', maxWidth: 100, initialSort: 'asc' },
  { field: 'name', headerName: 'Name', minWidth: 200 },
  { field: 'category', headerName: 'Category' },
  { field: 'brand', headerName: 'Brand' },
  {
    field: 'price',
    headerName: 'Price',
    type: 'rightAligned',
    sortingOrder: ['desc', 'asc'], // first click = most expensive first
    valueFormatter: (p) => formatMoney(p.value),
  },
  {
    field: 'created_at',
    headerName: 'Created',
    sortingOrder: ['desc', 'asc'],
    valueFormatter: (p) => formatDateTime(p.value),
  },
];

const DEFAULT_COL_DEF: ColDef<Product> = {
  flex: 1,
  minWidth: 120,
  sortable: true,
  sortingOrder: ['asc', 'desc'], // no "unsorted" third state
  // The server already sorted the rows. Returning 0 ("equal") for every pair tells AG Grid
  // to keep that order instead of re-sorting the current page in the browser.
  comparator: () => 0,
};

/** The last finished request: its params and either the data or an error message. */
interface Result {
  params: object;
  data?: ProductPage;
  error?: string;
}

export default function ProductsPage() {
  const filterOptions = useFilterOptions();

  // --- State owned by this page (everything the request depends on) ---
  const [filters, setFilters] = useState<FilterValues>({});
  const [sort, setSort] = useState<Sort>(DEFAULT_SORT);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState<PageSize>(100);
  const [result, setResult] = useState<Result | null>(null);

  // useMemo returns the SAME object until one of its inputs changes. The effect below
  // depends on `params`, so it re-runs (= refetches) exactly when the request changes.
  const params = useMemo(
    () => ({
      ...productFilterParams(filters),
      sort_by: sort.sortBy,
      sort_order: sort.sortOrder,
      page,
      page_size: pageSize,
    }),
    [filters, sort, page, pageSize],
  );

  // Fetch whenever params change. AbortController cancels a request that is no longer
  // needed (e.g. the user clicked "Next" twice quickly), so an old, slow response can
  // never overwrite a newer one.
  useEffect(() => {
    const controller = new AbortController();
    fetchProducts(params, controller.signal)
      .then((data) => setResult({ params, data }))
      .catch((error: Error) => {
        if (!controller.signal.aborted) setResult({ params, error: error.message });
      });
    return () => controller.abort();
  }, [params]);

  // Derived state: not stored, computed during render. We are loading whenever the last
  // finished request was for different params than the current ones.
  const loading = result?.params !== params;
  const error = loading ? undefined : result?.error;
  const data = result?.data;

  // --- Event handlers: any change of filters / sort / page size goes back to page 1 ---
  function changeFilters(next: FilterValues) {
    setFilters(next);
    setPage(1);
  }

  function changePageSize(next: PageSize) {
    setPageSize(next);
    setPage(1);
  }

  function handleSortChanged(event: SortChangedEvent<Product>) {
    const sorted = event.api.getColumnState().find((column) => column.sort);
    setSort(
      sorted
        ? { sortBy: sorted.colId as ProductSortField, sortOrder: sorted.sort as SortOrder }
        : DEFAULT_SORT,
    );
    setPage(1);
  }

  return (
    <section className={styles.page}>
      <h1>Products</h1>

      <FilterBar
        definitions={productFilterDefs(filterOptions)}
        values={filters}
        onChange={changeFilters}
      />

      {error && (
        <p role="alert" className={styles.error}>
          Could not load products: {error}
        </p>
      )}

      <div className={styles.grid}>
        <AgGridReact<Product>
          theme={gridTheme}
          rowData={data?.items ?? []}
          columnDefs={COLUMNS}
          defaultColDef={DEFAULT_COL_DEF}
          loading={loading}
          suppressMultiSort
          onSortChanged={handleSortChanged}
        />
      </div>

      <Pagination
        page={page}
        pageSize={pageSize}
        total={data?.total ?? 0}
        onPageChange={setPage}
        onPageSizeChange={changePageSize}
      />
    </section>
  );
}
