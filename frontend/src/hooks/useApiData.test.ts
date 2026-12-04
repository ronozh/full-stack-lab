import { act, renderHook, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { useApiData } from './useApiData';

// A fetcher we control by hand: each call returns a promise we resolve/reject later.
function controllableFetcher() {
  const calls: {
    params: { q: number };
    resolve: (v: string) => void;
    reject: (e: Error) => void;
    signal: AbortSignal;
  }[] = [];
  const fetcher = vi.fn(
    (params: { q: number }, signal: AbortSignal) =>
      new Promise<string>((resolve, reject) => calls.push({ params, resolve, reject, signal })),
  );
  return { fetcher, calls };
}

describe('useApiData', () => {
  it('is loading until the request resolves, then returns the data', async () => {
    const { fetcher, calls } = controllableFetcher();
    const params = { q: 1 };
    const { result } = renderHook(() => useApiData(fetcher, params));

    expect(result.current.loading).toBe(true);
    await act(async () => calls.at(-1)!.resolve('one'));

    expect(result.current).toEqual({ loading: false, data: 'one', error: undefined });
  });

  it('cancels the previous request when params change', async () => {
    const { fetcher, calls } = controllableFetcher();
    const { result, rerender } = renderHook(({ params }) => useApiData(fetcher, params), {
      initialProps: { params: { q: 1 } },
    });
    const first = calls.at(-1)!;

    rerender({ params: { q: 2 } });

    expect(first.signal.aborted).toBe(true);
    expect(result.current.loading).toBe(true);
    await act(async () => calls.at(-1)!.resolve('two'));
    expect(result.current.data).toBe('two');
  });

  it('reports errors', async () => {
    const { fetcher, calls } = controllableFetcher();
    const params = { q: 1 };
    const { result } = renderHook(() => useApiData(fetcher, params));

    await act(async () => calls.at(-1)!.reject(new Error('boom')));

    await waitFor(() => expect(result.current.error).toBe('boom'));
    expect(result.current.loading).toBe(false);
  });
});
