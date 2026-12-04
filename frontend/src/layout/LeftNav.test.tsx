import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { LeftNav } from './LeftNav';

describe('LeftNav', () => {
  it('renders one link per nav item and highlights the current page', () => {
    // MemoryRouter = a router that keeps the URL in memory: perfect for tests.
    render(
      <MemoryRouter initialEntries={['/products']}>
        <LeftNav
          items={[
            { to: '/products', label: 'Products' },
            { to: '/users', label: 'Users' },
          ]}
        />
      </MemoryRouter>,
    );

    expect(screen.getAllByRole('link')).toHaveLength(2);
    expect(screen.getByRole('link', { name: 'Products' })).toHaveAttribute('aria-current', 'page');
    expect(screen.getByRole('link', { name: 'Users' })).not.toHaveAttribute('aria-current');
  });
});
