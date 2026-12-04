// TypeScript "discriminated union": every FilterDef has a `type` field, and TypeScript
// narrows to the right shape when you check it, e.g. `if (def.type === 'select') def.options`.
export type FilterDef =
  | { key: string; label: string; type: 'text'; inputType?: 'text' | 'number' }
  | { key: string; label: string; type: 'select'; options: string[] }
  | { key: string; label: string; type: 'numberRange' }
  | { key: string; label: string; type: 'dateRange' };

/** Both bounds are kept as strings, exactly as typed into the <input>s ('' = no bound). */
export type RangeValue = { min: string; max: string };
export type FilterValue = string | RangeValue;
/** Active filters by key, e.g. { category: 'Books', price: { min: '10', max: '' } } */
export type FilterValues = Record<string, FilterValue>;

export function isFilled(value: FilterValue | undefined): boolean {
  if (value === undefined) return false;
  if (typeof value === 'string') return value.trim() !== '';
  return value.min !== '' || value.max !== '';
}

export function emptyValue(def: FilterDef): FilterValue {
  return def.type === 'numberRange' || def.type === 'dateRange' ? { min: '', max: '' } : '';
}

export function formatChip(def: FilterDef, value: FilterValue): string {
  if (typeof value === 'string') return `${def.label}: ${value}`;
  if (value.min && value.max) return `${def.label}: ${value.min} – ${value.max}`;
  return value.min ? `${def.label}: ≥ ${value.min}` : `${def.label}: ≤ ${value.max}`;
}

/** Read a text/select filter value in a type-safe way (undefined if not set). */
export function stringFilter(filters: FilterValues, key: string): string | undefined {
  const value = filters[key];
  return typeof value === 'string' ? value : undefined;
}

/** Read a range filter value in a type-safe way (undefined if not set). */
export function rangeFilter(filters: FilterValues, key: string): RangeValue | undefined {
  const value = filters[key];
  return typeof value === 'object' ? value : undefined;
}
