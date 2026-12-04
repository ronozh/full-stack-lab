import type { ColDef } from 'ag-grid-community';
import { FilterBar } from '../../components/FilterBar/FilterBar';
import { GridPage } from '../../components/GridPage/GridPage';
import { OffsetPagination } from '../../components/Pagination/OffsetPagination';
import { ServerGrid } from '../../components/ServerGrid/ServerGrid';
import { formatDateTime } from '../../format';
import { useFilterOptions } from '../../hooks/useFilterOptions';
import { useOffsetGrid } from '../../hooks/useOffsetGrid';
import {
  DEFAULT_USER_SORT,
  fetchUsers,
  userFilterDefs,
  userFilterParams,
  type User,
} from './usersApi';

const COLUMNS: ColDef<User>[] = [
  { field: 'id', headerName: 'ID', maxWidth: 100, initialSort: 'asc' },
  { field: 'name', headerName: 'Name', minWidth: 180 },
  { field: 'email', headerName: 'Email', minWidth: 260 },
  { field: 'tier', headerName: 'Tier', maxWidth: 140 },
  { field: 'country', headerName: 'Country' },
  {
    field: 'created_at',
    headerName: 'Created (UTC)',
    sortingOrder: ['desc', 'asc'],
    valueFormatter: (p) => formatDateTime(p.value),
  },
];

/** Same pattern as ProductsPage: only the columns, filters and API differ. */
export default function UsersPage() {
  const filterOptions = useFilterOptions();
  const grid = useOffsetGrid({
    fetchPage: fetchUsers,
    toFilterParams: userFilterParams,
    defaultSort: DEFAULT_USER_SORT,
  });

  return (
    <GridPage
      title="Users"
      error={grid.error}
      filters={
        <FilterBar
          definitions={userFilterDefs(filterOptions)}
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
