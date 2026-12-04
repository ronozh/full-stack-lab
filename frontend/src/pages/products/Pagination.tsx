import { PAGE_SIZES, type PageSize } from './pageSizes';
import styles from './Pagination.module.css';

interface PaginationProps {
  page: number;
  pageSize: PageSize;
  total: number;
  onPageChange: (page: number) => void;
  onPageSizeChange: (pageSize: PageSize) => void;
}

/** Footer for OFFSET pagination: we know the exact total, so we can jump anywhere. */
export function Pagination({
  page,
  pageSize,
  total,
  onPageChange,
  onPageSizeChange,
}: PaginationProps) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const isFirst = page <= 1;
  const isLast = page >= totalPages;

  return (
    <div className={styles.pagination}>
      <label className={styles.pageSize}>
        Rows per page
        <select
          value={pageSize}
          onChange={(e) => onPageSizeChange(Number(e.target.value) as PageSize)}
        >
          {PAGE_SIZES.map((size) => (
            <option key={size} value={size}>
              {size}
            </option>
          ))}
        </select>
      </label>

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
