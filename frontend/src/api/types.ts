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
