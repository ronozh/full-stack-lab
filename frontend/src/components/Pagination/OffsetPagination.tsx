import { PageSizeSelect } from './PageSizeSelect';
import type { PageSize } from './pageSizes';
import styles from './Pagination.module.css';

interface OffsetPaginationProps {
  page: number;
  pageSize: PageSize;
  total: number;
  /** Disable navigation, e.g. while loading: `total` may still belong to the old filters. */
  disabled?: boolean;
  onPageChange: (page: number) => void;
  onPageSizeChange: (pageSize: PageSize) => void;
}

/** Footer for OFFSET pagination: we know the exact total, so we can jump to any page. */
export function OffsetPagination({
  page,
  pageSize,
  total,
  disabled = false,
  onPageChange,
  onPageSizeChange,
}: OffsetPaginationProps) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const isFirst = disabled || page <= 1;
  const isLast = disabled || page >= totalPages;

  return (
    <div className={styles.pagination}>
      <PageSizeSelect value={pageSize} onChange={onPageSizeChange} />
      <span className={styles.status}>
        Page {page} of {totalPages} · {total.toLocaleString('en-US')} rows
      </span>
      <div className={styles.buttons}>
        <button
          type="button"
          aria-label="First page"
          disabled={isFirst}
          onClick={() => onPageChange(1)}
        >
          « First
        </button>
        <button
          type="button"
          aria-label="Previous page"
          disabled={isFirst}
          onClick={() => onPageChange(page - 1)}
        >
          ‹ Prev
        </button>
        <button
          type="button"
          aria-label="Next page"
          disabled={isLast}
          onClick={() => onPageChange(page + 1)}
        >
          Next ›
        </button>
        <button
          type="button"
          aria-label="Last page"
          disabled={isLast}
          onClick={() => onPageChange(totalPages)}
        >
          Last »
        </button>
      </div>
    </div>
  );
}
