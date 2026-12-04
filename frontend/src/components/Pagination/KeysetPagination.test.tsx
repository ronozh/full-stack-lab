import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { KeysetPagination } from './KeysetPagination';

function setup(props: { hasPrev: boolean; hasNext: boolean; total: number; isCapped: boolean }) {
  const handlers = { onPrev: vi.fn(), onNext: vi.fn(), onPageSizeChange: vi.fn() };
  render(
    <KeysetPagination
      hasPrev={props.hasPrev}
      hasNext={props.hasNext}
      totalCapped={props.total}
      isCapped={props.isCapped}
      pageSize={100}
      {...handlers}
    />,
  );
  return { ...handlers, user: userEvent.setup() };
}

describe('KeysetPagination', () => {
  it('shows "10,000+ rows" when the count is capped', () => {
    setup({ hasPrev: false, hasNext: true, total: 10_000, isCapped: true });
    expect(screen.getByText('10,000+ rows')).toBeInTheDocument();
  });

  it('shows the exact count when it is below the cap', () => {
    setup({ hasPrev: false, hasNext: true, total: 2_000, isCapped: false });
    expect(screen.getByText('2,000 rows')).toBeInTheDocument();
  });

  it('only has Prev and Next (no First/Last, no page numbers)', () => {
    setup({ hasPrev: true, hasNext: true, total: 10_000, isCapped: true });
    expect(screen.getAllByRole('button').map((b) => b.getAttribute('aria-label'))).toEqual([
      'Previous page',
      'Next page',
    ]);
    expect(screen.queryByText(/Page \d+ of/)).not.toBeInTheDocument();
  });

  it('disables Prev on the first page and Next on the last page', () => {
    setup({ hasPrev: false, hasNext: false, total: 5, isCapped: false });
    expect(screen.getByRole('button', { name: 'Previous page' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Next page' })).toBeDisabled();
  });

  it('calls onPrev / onNext / onPageSizeChange', async () => {
    const { onPrev, onNext, onPageSizeChange, user } = setup({
      hasPrev: true,
      hasNext: true,
      total: 10_000,
      isCapped: true,
    });

    await user.click(screen.getByRole('button', { name: 'Previous page' }));
    await user.click(screen.getByRole('button', { name: 'Next page' }));
    await user.selectOptions(screen.getByLabelText('Rows per page'), '500');

    expect(onPrev).toHaveBeenCalledOnce();
    expect(onNext).toHaveBeenCalledOnce();
    expect(onPageSizeChange).toHaveBeenCalledWith(500);
  });
});
