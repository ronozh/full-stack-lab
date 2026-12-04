import { getJson, type QueryParams } from '../../api/client';
import type { FilterOptions } from '../../api/filterOptions';
import type { KeysetPage, Sort } from '../../api/types';
import {
  rangeFilter,
  stringFilter,
  type FilterDef,
  type FilterValues,
} from '../../components/FilterBar/filterTypes';

// Mirrors TransactionOut in backend/app/schemas/transactions.py (flattened JOIN result).
export interface Transaction {
  id: number;
  created_at: string;
  user_id: number;
  user_name: string;
  user_tier: string;
  product_id: number;
  product_name: string;
  product_category: string;
  quantity: number;
  total_amount: string;
  status: 'pending' | 'paid' | 'shipped' | 'cancelled';
}

export type TransactionSortField = 'created_at' | 'total_amount';
export const DEFAULT_TRANSACTION_SORT: Sort<TransactionSortField> = {
  sortBy: 'created_at',
  sortOrder: 'desc',
};

export function transactionFilterDefs(options: FilterOptions): FilterDef[] {
  return [
    { key: 'date', label: 'Date', type: 'dateRange' },
    { key: 'user_tier', label: 'User tier', type: 'select', options: options.tiers },
    {
      key: 'product_category',
      label: 'Product category',
      type: 'select',
      options: options.categories,
    },
    { key: 'status', label: 'Status', type: 'select', options: options.statuses },
    { key: 'user_id', label: 'User ID', type: 'text', inputType: 'number' },
  ];
}

export function transactionFilterParams(filters: FilterValues): QueryParams {
  const date = rangeFilter(filters, 'date');
  return {
    date_from: date?.min,
    date_to: date?.max,
    user_tier: stringFilter(filters, 'user_tier'),
    product_category: stringFilter(filters, 'product_category'),
    status: stringFilter(filters, 'status'),
    user_id: stringFilter(filters, 'user_id'),
  };
}

export function fetchTransactions(
  params: QueryParams,
  signal?: AbortSignal,
): Promise<KeysetPage<Transaction>> {
  return getJson<KeysetPage<Transaction>>('/api/transactions', params, signal);
}
