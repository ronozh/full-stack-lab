import type { ColDef } from 'ag-grid-community';
import { FilterBar } from '../../components/FilterBar/FilterBar';
import { GridPage } from '../../components/GridPage/GridPage';
import { KeysetPagination } from '../../components/Pagination/KeysetPagination';
import { ServerGrid } from '../../components/ServerGrid/ServerGrid';
import { formatDateTime, formatMoney } from '../../format';
import { useFilterOptions } from '../../hooks/useFilterOptions';
import { useKeysetGrid } from '../../hooks/useKeysetGrid';
import {
  DEFAULT_TRANSACTION_SORT,
  fetchTransactions,
  transactionFilterDefs,
  transactionFilterParams,
  type Transaction,
} from './transactionsApi';

// Only created_at and total_amount are sortable: each has a (column, id) index that
// keyset pagination needs. Every other column sets `sortable: false`.
const COLUMNS: ColDef<Transaction>[] = [
  { field: 'id', headerName: 'ID', maxWidth: 110, sortable: false },
  {
    field: 'created_at',
    headerName: 'Date (UTC)',
    minWidth: 160,
    initialSort: 'desc',
    sortingOrder: ['desc', 'asc'],
    valueFormatter: (p) => formatDateTime(p.value),
  },
  { field: 'user_name', headerName: 'User', sortable: false },
  { field: 'user_tier', headerName: 'Tier', maxWidth: 110, sortable: false },
  { field: 'product_name', headerName: 'Product', sortable: false },
  { field: 'product_category', headerName: 'Category', sortable: false },
  { field: 'quantity', headerName: 'Qty', maxWidth: 90, type: 'rightAligned', sortable: false },
  {
    field: 'total_amount',
    headerName: 'Total',
    type: 'rightAligned',
    sortingOrder: ['desc', 'asc'],
    valueFormatter: (p) => formatMoney(p.value),
  },
  { field: 'status', headerName: 'Status', maxWidth: 130, sortable: false },
];

export default function TransactionsPage() {
  const filterOptions = useFilterOptions();
  const grid = useKeysetGrid({
    fetchPage: fetchTransactions,
    toFilterParams: transactionFilterParams,
    defaultSort: DEFAULT_TRANSACTION_SORT,
  });

  return (
    <GridPage
      title="Transactions"
      error={grid.error}
      filters={
        <FilterBar
          definitions={transactionFilterDefs(filterOptions)}
          values={grid.filters}
          onChange={grid.changeFilters}
        />
      }
      footer={
        <KeysetPagination
          // While a request is in flight, disable both buttons (no double clicks).
          hasPrev={!grid.loading && Boolean(grid.data?.prev_cursor)}
          hasNext={!grid.loading && Boolean(grid.data?.next_cursor)}
          totalCapped={grid.data?.total_capped ?? 0}
          isCapped={grid.data?.is_capped ?? false}
          pageSize={grid.pageSize}
          onPrev={grid.goPrev}
          onNext={grid.goNext}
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
