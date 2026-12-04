import { getJson, type QueryParams } from '../../api/client';
import type { FilterOptions } from '../../api/filterOptions';
import type { FilterDef, FilterValues, RangeValue } from './filterTypes';

// These types mirror the backend's Pydantic schemas (backend/app/schemas/products.py).
export interface Product {
  id: number;
  name: string;
  category: string;
  brand: string;
  price: string; // money arrives as a string ("9.99") to stay exact
  created_at: string; // ISO 8601 date-time
}

export interface ProductPage {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
}

export type ProductSortField = 'id' | 'name' | 'category' | 'brand' | 'price' | 'created_at';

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
  const price = filters.price as RangeValue | undefined;
  return {
    name: filters.name as string | undefined,
    category: filters.category as string | undefined,
    brand: filters.brand as string | undefined,
    price_min: price?.min,
    price_max: price?.max,
  };
}

export function fetchProducts(params: QueryParams, signal?: AbortSignal): Promise<ProductPage> {
  return getJson<ProductPage>('/api/products', params, signal);
}
