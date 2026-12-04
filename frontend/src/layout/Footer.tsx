import styles from './Footer.module.css';

export function Footer({ className = '' }: { className?: string }) {
  return (
    <footer className={`${styles.footer} ${className}`}>
      Data Grid Admin · a full-stack learning project · React + FastAPI + PostgreSQL
    </footer>
  );
}
