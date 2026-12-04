import { describe, expect, it } from 'vitest';
import { formatDateTime, formatMoney } from './format';

describe('format', () => {
  it('shows date-times in UTC, the same time zone the API date filters use', () => {
    // 22:00 UTC is already the next day in Sydney: the grid must still say Dec 30.
    expect(formatDateTime('2025-12-30T22:00:00Z')).toBe('2025-12-30 22:00');
  });

  it('formats money as US dollars', () => {
    expect(formatMoney('1234.5')).toBe('$1,234.50');
  });
});
