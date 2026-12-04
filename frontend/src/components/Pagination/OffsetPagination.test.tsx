import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { OffsetPagination } from './OffsetPagination';

function setup(props: {
  page: number;
  total: number;
  pageSize?: 100 | 300 | 500;
  disabled?: boolean;
}) {
  const onPageChange = vi.fn();
  const onPageSizeChange = vi.fn();
  render(
    <OffsetPagination
      page={props.page}
      pageSize={props.pageSize ?? 100}
      total={props.total}
      disabled={props.disabled}
      onPageChange={onPageChange}
      onPageSizeChange={onPageSizeChange}
    />,
  );
  return { onPageChange, onPageSizeChange, user: userEvent.setup() };
}

const button = (name: string) => screen.getByRole('button', { name });

describe('OffsetPagination', () => {
  it('shows the page position and exact row count', () => {
    setup({ page: 2, total: 1000 });
    expect(screen.getByText('Page 2 of 10 · 1,000 rows')).toBeInTheDocument();
  });

  it('disables First/Prev on the first page', () => {
    setup({ page: 1, total: 1000 });
    expect(button('First page')).toBeDisabled();
    expect(button('Previous page')).toBeDisabled();
    expect(button('Next page')).toBeEnabled();
    expect(button('Last page')).toBeEnabled();
  });

  it('disables Next/Last on the last page', () => {
    setup({ page: 10, total: 1000 });
    expect(button('Next page')).toBeDisabled();
    expect(button('Last page')).toBeDisabled();
  });

  it('asks for the right page when buttons are clicked', async () => {
    const { onPageChange, user } = setup({ page: 5, total: 1000 });

    await user.click(button('First page'));
    await user.click(button('Previous page'));
    await user.click(button('Next page'));
    await user.click(button('Last page'));

    expect(onPageChange.mock.calls).toEqual([[1], [4], [6], [10]]);
  });

  it('disables navigation while a request is in flight (total may be stale)', () => {
    setup({ page: 5, total: 1000, disabled: true });
    for (const name of ['First page', 'Previous page', 'Next page', 'Last page']) {
      expect(button(name)).toBeDisabled();
    }
  });

  it('handles an empty result', () => {
    setup({ page: 1, total: 0 });
    expect(screen.getByText('Page 1 of 1 · 0 rows')).toBeInTheDocument();
    expect(button('Next page')).toBeDisabled();
  });

  it('offers page sizes 100, 300 and 500', async () => {
    const { onPageSizeChange, user } = setup({ page: 1, total: 1000 });

    const select = screen.getByLabelText('Rows per page');
    expect([...select.querySelectorAll('option')].map((o) => o.value)).toEqual([
      '100',
      '300',
      '500',
    ]);
    await user.selectOptions(select, '300');

    expect(onPageSizeChange).toHaveBeenCalledWith(300);
  });
});
