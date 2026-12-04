// The single list of grid pages. The router (App.tsx) and the left navigation are both
// generated from it, so adding a page = adding one entry here.
import type { ComponentType } from 'react';
import ProductsPage from './pages/products/ProductsPage';
import TransactionsPage from './pages/transactions/TransactionsPage';
import UsersPage from './pages/users/UsersPage';

export interface PageConfig {
  path: string;
  label: string;
  Component: ComponentType;
}

export const PAGES: PageConfig[] = [
  { path: 'products', label: 'Products', Component: ProductsPage },
  { path: 'users', label: 'Users', Component: UsersPage },
  { path: 'transactions', label: 'Transactions', Component: TransactionsPage },
];
