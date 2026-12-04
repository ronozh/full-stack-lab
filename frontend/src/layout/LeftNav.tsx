import { NavLink } from 'react-router';
import styles from './LeftNav.module.css';

export interface NavItem {
  to: string;
  label: string;
}

/** Config-driven navigation: pass a list of items, get one link per item. */
export function LeftNav({ items }: { items: NavItem[] }) {
  return (
    <nav className={styles.nav} aria-label="Main">
      <ul>
        {items.map((item) => (
          <li key={item.to}>
            {/* NavLink knows whether its URL is the current one: it adds
                aria-current="page" and lets us pick a different class when active. */}
            <NavLink
              to={item.to}
              className={({ isActive }) =>
                isActive ? `${styles.link} ${styles.active}` : styles.link
              }
            >
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}
