export const PAGE_SIZES = [100, 300, 500] as const;
// `(typeof PAGE_SIZES)[number]` turns the array into the union type 100 | 300 | 500.
export type PageSize = (typeof PAGE_SIZES)[number];
