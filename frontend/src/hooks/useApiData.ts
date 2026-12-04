import { useEffect, useState } from 'react';

interface Result<Params, Data> {
  params: Params;
  data?: Data;
  error?: string;
}

/**
 * Fetch data for `params`, and fetch again whenever `params` changes.
 *
 * - `params` must keep the same identity until it really changes (build it with useMemo),
 *   because the effect re-runs whenever it is a different object.
 * - AbortController cancels the previous request when params change, so a slow old
 *   response can never overwrite a newer one.
 * - `loading` is DERIVED, not stored: we are loading whenever the last finished request
 *   was for different params than the current ones.
 * - While loading, `data` still holds the previous result, so the grid does not flash empty.
 */
export function useApiData<Params, Data>(
  fetcher: (params: Params, signal: AbortSignal) => Promise<Data>,
  params: Params,
) {
  const [result, setResult] = useState<Result<Params, Data> | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    fetcher(params, controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) setResult({ params, data });
      })
      .catch((error: Error) => {
        if (!controller.signal.aborted) setResult({ params, error: error.message });
      });
    return () => controller.abort(); // cleanup runs before the next effect and on unmount
  }, [fetcher, params]);

  const loading = result?.params !== params;
  return { loading, data: result?.data, error: loading ? undefined : result?.error };
}
