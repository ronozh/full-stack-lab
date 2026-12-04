import type { ColDef } from 'ag-grid-community';
import { FilterBar } from '../../components/FilterBar/FilterBar';
import { GridPage } from '../../components/GridPage/GridPage';
import { OffsetPagination } from '../../components/Pagination/OffsetPagination';
import { ServerGrid } from '../../components/ServerGrid/ServerGrid';
import { formatDateTime, formatMoney } from '../../format';
import { useFilterOptions } from '../../hooks/useFilterOptions';
import { useOffsetGrid } from '../../hooks/useOffsetGrid';
import {
  DEFAULT_PRODUCT_SORT,
  fetchProducts,
  productFilterDefs,
  productFilterParams,
  type Product,
} from './productsApi';

// Column definitions live OUTSIDE the component: they never change, so we avoid creating a
// new array on every render (which would make AG Grid think the columns changed).
// `field` is also the column id, which is exactly the API's sort_by value.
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
    headerName: 'Created (UTC)',
    sortingOrder: ['desc', 'asc'],
    valueFormatter: (p) => formatDateTime(p.value),
  },
];

export default function ProductsPage() {
  const filterOptions = useFilterOptions();
  const grid = useOffsetGrid({
    fetchPage: fetchProducts,
    toFilterParams: productFilterParams,
    defaultSort: DEFAULT_PRODUCT_SORT,
  });

  return (
    <GridPage
      title="Products"
      error={grid.error}
      filters={
        <FilterBar
          definitions={productFilterDefs(filterOptions)}
          values={grid.filters}
          onChange={grid.changeFilters}
        />
      }
      footer={
        <OffsetPagination
          page={grid.page}
          pageSize={grid.pageSize}
          total={grid.data?.total ?? 0}
          disabled={grid.loading}
          onPageChange={grid.setPage}
          onPageSizeChange={grid.changePageSize}
        />
      }
    >
      <ServerGrid
        rows={grid.data?.items ?? []}
        columns={COLUMNS}
        loading={grid.loading}
        onSortChange={grid.changeSort}
      />
    </GridPage>
  );
}
