import { createBrowserRouter, Navigate, RouterProvider } from 'react-router';
import { AppShell } from './layout/AppShell';
import NotFoundPage from './pages/NotFoundPage';
import { PAGES } from './pageRegistry';

const navItems = PAGES.map((page) => ({ to: `/${page.path}`, label: page.label }));

// Client-side routing: the browser loads index.html ONCE. Afterwards React Router reads the
// URL and decides which component to render, without asking the server for a new page.
const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell navItems={navItems} />, // the layout route wraps all pages
    children: [
      { index: true, element: <Navigate to={navItems[0]!.to} replace /> }, // "/" -> first page
      ...PAGES.map(({ path, Component }) => ({ path, Component })),
      { path: '*', Component: NotFoundPage },
    ],
  },
]);

export default function App() {
  return <RouterProvider router={router} />;
}
