import { Outlet } from 'react-router';
import styles from './AppShell.module.css';
import { Footer } from './Footer';
import { Header } from './Header';
import { LeftNav, type NavItem } from './LeftNav';

/**
 * The frame around every page. <Outlet /> is where React Router renders the page that
 * matches the current URL; header, nav and footer stay mounted while you navigate.
 */
export function AppShell({ navItems }: { navItems: NavItem[] }) {
  return (
    <div className={styles.shell}>
      <Header className={styles.header} />
      <div className={styles.nav}>
        <LeftNav items={navItems} />
      </div>
      <main className={styles.main}>
        <Outlet />
      </main>
      <Footer className={styles.footer} />
    </div>
  );
}
