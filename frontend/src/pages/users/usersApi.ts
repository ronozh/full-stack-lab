import { getJson, type QueryParams } from '../../api/client';
import type { FilterOptions } from '../../api/filterOptions';
import type { OffsetPage, Sort } from '../../api/types';
import {
  rangeFilter,
  stringFilter,
  type FilterDef,
  type FilterValues,
} from '../../components/FilterBar/filterTypes';

// Mirrors UserOut in backend/app/schemas/users.py.
export interface User {
  id: number;
  name: string;
  email: string;
  tier: 'gold' | 'silver' | 'bronze';
  country: string;
  created_at: string;
}

export type UserSortField = 'id' | 'name' | 'email' | 'tier' | 'country' | 'created_at';
export const DEFAULT_USER_SORT: Sort<UserSortField> = { sortBy: 'id', sortOrder: 'asc' };

export function userFilterDefs(options: FilterOptions): FilterDef[] {
  return [
    { key: 'name', label: 'Name contains', type: 'text' },
    { key: 'tier', label: 'Tier', type: 'select', options: options.tiers },
    { key: 'country', label: 'Country', type: 'select', options: options.countries },
    { key: 'created', label: 'Created', type: 'dateRange' },
  ];
}

export function userFilterParams(filters: FilterValues): QueryParams {
  const created = rangeFilter(filters, 'created');
  return {
    name: stringFilter(filters, 'name'),
    tier: stringFilter(filters, 'tier'),
    country: stringFilter(filters, 'country'),
    created_from: created?.min,
    created_to: created?.max,
  };
}

export function fetchUsers(params: QueryParams, signal?: AbortSignal): Promise<OffsetPage<User>> {
  return getJson<OffsetPage<User>>('/api/users', params, signal);
}
