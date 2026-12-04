import { getJson, type QueryParams } from '../../api/client';
import type { FilterOptions } from '../../api/filterOptions';
import type { OffsetPage, Sort } from '../../api/types';
import {
  rangeFilter,
  stringFilter,
  type FilterDef,
  type FilterValues,
} from '../../components/FilterBar/filterTypes';

// Mirrors ProductOut in backend/app/schemas/products.py.
export interface Product {
  id: number;
  name: string;
  category: string;
  brand: string;
  price: string; // money arrives as a string ("9.99") to stay exact
  created_at: string; // ISO 8601 date-time
}

export type ProductSortField = 'id' | 'name' | 'category' | 'brand' | 'price' | 'created_at';
export const DEFAULT_PRODUCT_SORT: Sort<ProductSortField> = { sortBy: 'id', sortOrder: 'asc' };

export function productFilterDefs(options: FilterOptions): FilterDef[] {
  return [
    { key: 'name', label: 'Name contains', type: 'text' },
    { key: 'category', label: 'Category', type: 'select', options: options.categories },
    { key: 'brand', label: 'Brand', type: 'select', options: options.brands },
    { key: 'price', label: 'Price', type: 'numberRange' },
  ];
}

/** UI filter values -> API query parameters. */
export function productFilterParams(filters: FilterValues): QueryParams {
  const price = rangeFilter(filters, 'price');
  return {
    name: stringFilter(filters, 'name'),
    category: stringFilter(filters, 'category'),
    brand: stringFilter(filters, 'brand'),
    price_min: price?.min,
    price_max: price?.max,
  };
}

export function fetchProducts(
  params: QueryParams,
  signal?: AbortSignal,
): Promise<OffsetPage<Product>> {
  return getJson<OffsetPage<Product>>('/api/products', params, signal);
}
