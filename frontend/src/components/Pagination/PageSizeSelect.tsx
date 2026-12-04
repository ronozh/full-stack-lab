import { PAGE_SIZES, type PageSize } from './pageSizes';
import styles from './Pagination.module.css';

interface PageSizeSelectProps {
  value: PageSize;
  onChange: (pageSize: PageSize) => void;
}

/** "Rows per page" dropdown shared by both pagination footers. */
export function PageSizeSelect({ value, onChange }: PageSizeSelectProps) {
  return (
    <label className={styles.pageSize}>
      Rows per page
      <select value={value} onChange={(e) => onChange(Number(e.target.value) as PageSize)}>
        {PAGE_SIZES.map((size) => (
          <option key={size} value={size}>
            {size}
          </option>
        ))}
      </select>
    </label>
  );
}
