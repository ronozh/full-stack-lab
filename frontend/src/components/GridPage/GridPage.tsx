import type { ReactNode } from 'react';
import styles from './GridPage.module.css';

interface GridPageProps {
  title: string;
  filters: ReactNode;
  error?: string;
  children: ReactNode; // the grid
  footer: ReactNode; // the pagination
}

/** The shared page layout: title, filter bar, error message, grid, pagination footer. */
export function GridPage({ title, filters, error, children, footer }: GridPageProps) {
  return (
    <section className={styles.page}>
      <h1>{title}</h1>
      {filters}
      {error && (
        <p role="alert" className={styles.error}>
          Could not load data: {error}
        </p>
      )}
      <div className={styles.grid}>{children}</div>
      {footer}
    </section>
  );
}
