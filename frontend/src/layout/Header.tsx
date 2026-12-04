import { Link } from 'react-router';
import styles from './Header.module.css';

export function Header({ className = '' }: { className?: string }) {
  return (
    <header className={`${styles.header} ${className}`}>
      {/* <Link> changes the URL without a full page reload (client-side routing). */}
      <Link to="/" className={styles.brand}>
        <span className={styles.logo} aria-hidden="true">
          ▦
        </span>
        Data Grid Admin
      </Link>
    </header>
  );
}
