import { PageSizeSelect } from './PageSizeSelect';
import type { PageSize } from './pageSizes';
import styles from './Pagination.module.css';

interface KeysetPaginationProps {
  hasPrev: boolean;
  hasNext: boolean;
  totalCapped: number;
  isCapped: boolean;
  pageSize: PageSize;
  onPrev: () => void;
  onNext: () => void;
  onPageSizeChange: (pageSize: PageSize) => void;
}

/**
 * Footer for KEYSET pagination. A cursor only knows "the rows after/before this one",
 * so there is no "Page X of Y", no First/Last, and only a capped row count.
 */
export function KeysetPagination({
  hasPrev,
  hasNext,
  totalCapped,
  isCapped,
  pageSize,
  onPrev,
  onNext,
  onPageSizeChange,
}: KeysetPaginationProps) {
  return (
    <div className={styles.pagination}>
      <PageSizeSelect value={pageSize} onChange={onPageSizeChange} />
      <span className={styles.status}>
        {totalCapped.toLocaleString('en-US')}
        {isCapped ? '+' : ''} rows
      </span>
      <div className={styles.buttons}>
        <button type="button" aria-label="Previous page" disabled={!hasPrev} onClick={onPrev}>
          ‹ Prev
        </button>
        <button type="button" aria-label="Next page" disabled={!hasNext} onClick={onNext}>
          Next ›
        </button>
      </div>
    </div>
  );
}
