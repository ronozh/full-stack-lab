import { useMemo, useState } from 'react';
import type { QueryParams } from '../api/client';
import type { KeysetPage, Sort } from '../api/types';
import type { FilterValues } from '../components/FilterBar/filterTypes';
import type { PageSize } from '../components/Pagination/pageSizes';
import { useApiData } from './useApiData';

interface Options<Row, SortField extends string> {
  fetchPage: (params: QueryParams, signal: AbortSignal) => Promise<KeysetPage<Row>>;
  toFilterParams: (filters: FilterValues) => QueryParams;
  defaultSort: Sort<SortField>;
}

/** Where we are: no cursor = first page; otherwise "the page next to / before `cursor`". */
type Position = { cursor: string; direction: 'next' | 'prev' } | null;

/**
 * The KEYSET twin of useOffsetGrid: instead of a page NUMBER we keep a cursor position.
 * Same filters/sort/page-size state, same reset-to-first-page rule, same useApiData.
 */
export function useKeysetGrid<Row, SortField extends string>({
  fetchPage,
  toFilterParams,
  defaultSort,
}: Options<Row, SortField>) {
  const [filters, setFilters] = useState<FilterValues>({});
  const [sort, setSort] = useState<Sort<SortField>>(defaultSort);
  const [pageSize, setPageSize] = useState<PageSize>(100);
  const [position, setPosition] = useState<Position>(null);

  const params = useMemo(
    () => ({
      ...toFilterParams(filters),
      sort_by: sort.sortBy,
      sort_order: sort.sortOrder,
      page_size: pageSize,
      cursor: position?.cursor,
      direction: position?.direction,
    }),
    [toFilterParams, filters, sort, pageSize, position],
  );
  const { data, error, loading } = useApiData(fetchPage, params);

  return {
    data,
    error,
    loading,
    filters,
    pageSize,
    goNext() {
      if (data?.next_cursor) setPosition({ cursor: data.next_cursor, direction: 'next' });
    },
    goPrev() {
      if (data?.prev_cursor) setPosition({ cursor: data.prev_cursor, direction: 'prev' });
    },
    // Changing filters, sort or page size makes old cursors meaningless: back to the start.
    changeFilters(next: FilterValues) {
      setFilters(next);
      setPosition(null);
    },
    changeSort(next: Sort | null) {
      setSort((next as Sort<SortField> | null) ?? defaultSort);
      setPosition(null);
    },
    changePageSize(next: PageSize) {
      setPageSize(next);
      setPosition(null);
    },
  };
}
