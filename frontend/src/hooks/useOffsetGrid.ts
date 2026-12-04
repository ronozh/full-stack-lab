import { useMemo, useState } from 'react';
import type { QueryParams } from '../api/client';
import type { OffsetPage, Sort } from '../api/types';
import type { FilterValues } from '../components/FilterBar/filterTypes';
import type { PageSize } from '../components/Pagination/pageSizes';
import { useApiData } from './useApiData';

interface Options<Row, SortField extends string> {
  fetchPage: (params: QueryParams, signal: AbortSignal) => Promise<OffsetPage<Row>>;
  toFilterParams: (filters: FilterValues) => QueryParams;
  defaultSort: Sort<SortField>;
}

/**
 * Everything an OFFSET-paginated grid page needs: filters, sort, page and page size
 * state, the request built from them, and the fetched data.
 *
 * Extracted in Milestone 4 from ProductsPage, once UsersPage needed the exact same logic.
 * The two pages now differ only in what is genuinely different: columns and filters.
 */
export function useOffsetGrid<Row, SortField extends string>({
  fetchPage,
  toFilterParams,
  defaultSort,
}: Options<Row, SortField>) {
  const [filters, setFilters] = useState<FilterValues>({});
  const [sort, setSort] = useState<Sort<SortField>>(defaultSort);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState<PageSize>(100);

  // Same object until an input changes -> useApiData refetches exactly when needed.
  const params = useMemo(
    () => ({
      ...toFilterParams(filters),
      sort_by: sort.sortBy,
      sort_order: sort.sortOrder,
      page,
      page_size: pageSize,
    }),
    [toFilterParams, filters, sort, page, pageSize],
  );
  const { data, error, loading } = useApiData(fetchPage, params);

  // Any change to filters, sort or page size returns to the first page.
  // React batches both setState calls into ONE re-render (and so one request).
  return {
    data,
    error,
    loading,
    filters,
    page,
    pageSize,
    setPage,
    changeFilters(next: FilterValues) {
      setFilters(next);
      setPage(1);
    },
    changeSort(next: Sort | null) {
      setSort((next as Sort<SortField> | null) ?? defaultSort);
      setPage(1);
    },
    changePageSize(next: PageSize) {
      setPageSize(next);
      setPage(1);
    },
  };
}
