import { getJson } from './client';

export interface FilterOptions {
  tiers: string[];
  categories: string[];
  brands: string[];
  countries: string[];
  statuses: string[];
}

export function fetchFilterOptions(signal?: AbortSignal): Promise<FilterOptions> {
  return getJson<FilterOptions>('/api/filter-options', {}, signal);
}
