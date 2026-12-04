// Types shared by every list endpoint. They mirror backend/app/schemas/common.py.

export type SortOrder = 'asc' | 'desc';

/** Generic: Sort<'price' | 'name'> only allows those sort fields. */
export interface Sort<Field extends string = string> {
  sortBy: Field;
  sortOrder: SortOrder;
}

export interface OffsetPage<Row> {
  items: Row[];
  total: number;
  page: number;
  page_size: number;
}

export interface KeysetPage<Row> {
  items: Row[];
  next_cursor: string | null; // null = last page
  prev_cursor: string | null; // null = first page
  total_capped: number;
  is_capped: boolean; // true = more than total_capped rows exist ("10,000+")
}
