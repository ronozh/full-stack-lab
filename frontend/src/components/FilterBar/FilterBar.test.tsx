import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { FilterBar } from './FilterBar';
import type { FilterDef, FilterValues } from './filterTypes';

const definitions: FilterDef[] = [
  { key: 'name', label: 'Name contains', type: 'text' },
  { key: 'category', label: 'Category', type: 'select', options: ['Books', 'Toys'] },
  { key: 'price', label: 'Price', type: 'numberRange' },
  { key: 'created', label: 'Created', type: 'dateRange' },
];

// Small helper: render with sensible defaults, return the onChange spy.
function setup(values: FilterValues = {}) {
  const onChange = vi.fn();
  render(<FilterBar definitions={definitions} values={values} onChange={onChange} />);
  return { onChange, user: userEvent.setup() };
}

describe('FilterBar', () => {
  it('shows no chips and a disabled "Clear all" when nothing is filtered', () => {
    setup();
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
    expect(screen.getByRole('button', { name: 'Clear all' })).toBeDisabled();
  });

  it('adds a select filter through the popover', async () => {
    const { onChange, user } = setup();

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));
    await user.selectOptions(screen.getByLabelText('Filter'), 'Category');
    await user.selectOptions(screen.getByLabelText('Value'), 'Books');
    await user.click(screen.getByRole('button', { name: 'Apply' }));

    expect(onChange).toHaveBeenCalledWith({ category: 'Books' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument(); // popover closed
  });

  it('adds a text filter and keeps existing filters', async () => {
    const { onChange, user } = setup({ category: 'Toys' });

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));
    await user.selectOptions(screen.getByLabelText('Filter'), 'Name contains');
    await user.type(screen.getByLabelText('Value'), 'lamp');
    await user.click(screen.getByRole('button', { name: 'Apply' }));

    expect(onChange).toHaveBeenCalledWith({ category: 'Toys', name: 'lamp' });
  });

  it('adds a number range filter with only one bound', async () => {
    const { onChange, user } = setup();

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));
    await user.selectOptions(screen.getByLabelText('Filter'), 'Price');
    await user.type(screen.getByLabelText('Min'), '10');
    await user.click(screen.getByRole('button', { name: 'Apply' }));

    expect(onChange).toHaveBeenCalledWith({ price: { min: '10', max: '' } });
  });

  it('disables Apply until a value is entered', async () => {
    const { user } = setup();

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));
    await user.selectOptions(screen.getByLabelText('Filter'), 'Name contains');

    expect(screen.getByRole('button', { name: 'Apply' })).toBeDisabled();
  });

  it('only offers filters that are not active yet', async () => {
    const { user } = setup({ category: 'Books' });

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));

    const offered = screen.getAllByRole('option').map((o) => o.textContent);
    expect(offered).not.toContain('Category');
    expect(offered).toContain('Price');
  });

  it('renders active filters as readable chips', () => {
    setup({
      category: 'Books',
      price: { min: '10', max: '50' },
      created: { min: '2025-01-01', max: '' },
    });

    expect(screen.getByText('Category: Books')).toBeInTheDocument();
    expect(screen.getByText('Price: 10 – 50')).toBeInTheDocument();
    expect(screen.getByText('Created: ≥ 2025-01-01')).toBeInTheDocument();
  });

  it('removes one chip', async () => {
    const { onChange, user } = setup({ category: 'Books', name: 'lamp' });

    await user.click(screen.getByRole('button', { name: 'Remove Category filter' }));

    expect(onChange).toHaveBeenCalledWith({ name: 'lamp' });
  });

  it('clears all filters', async () => {
    const { onChange, user } = setup({ category: 'Books', name: 'lamp' });

    await user.click(screen.getByRole('button', { name: 'Clear all' }));

    expect(onChange).toHaveBeenCalledWith({});
  });

  it('"+ Add filter" toggles the popover closed again', async () => {
    const { user } = setup();
    const addButton = screen.getByRole('button', { name: '+ Add filter' });

    await user.click(addButton);
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    await user.click(addButton);

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('closes the popover with Escape without changing anything', async () => {
    const { onChange, user } = setup();

    await user.click(screen.getByRole('button', { name: '+ Add filter' }));
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    await user.keyboard('{Escape}');

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(onChange).not.toHaveBeenCalled();
  });
});
