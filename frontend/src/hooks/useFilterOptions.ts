import { useEffect, useState } from 'react';
import { fetchFilterOptions, type FilterOptions } from '../api/filterOptions';

const EMPTY: FilterOptions = { tiers: [], categories: [], brands: [], countries: [], statuses: [] };

/**
 * Custom hook = a reusable function that uses other hooks. Loads the dropdown values once
 * when the component mounts; until then (or if it fails) the lists are empty.
 */
export function useFilterOptions(): FilterOptions {
  const [options, setOptions] = useState<FilterOptions>(EMPTY);

  useEffect(() => {
    const controller = new AbortController();
    fetchFilterOptions(controller.signal)
      .then(setOptions)
      .catch(() => {
        /* dropdowns just stay empty; the page itself still works */
      });
    return () => controller.abort(); // cleanup: cancel the request if we unmount first
  }, []); // [] = run once after the first render

  return options;
}
