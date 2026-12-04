import { useEffect, useId, useRef, useState, type ReactNode, type RefObject } from 'react';
import styles from './FilterBar.module.css';
import {
  emptyValue,
  formatChip,
  isFilled,
  type FilterDef,
  type FilterValue,
  type FilterValues,
  type RangeValue,
} from './filterTypes';

interface FilterBarProps {
  definitions: FilterDef[];
  values: FilterValues;
  onChange: (values: FilterValues) => void;
}

/**
 * A CONTROLLED component: it does not own the active filters. The parent passes them in
 * (`values`) and is told about changes (`onChange`). The parent owns the state because it
 * also needs it to build the API request ("lifting state up").
 * The only state kept here is UI-only: whether the popover is open.
 */
export function FilterBar({ definitions, values, onChange }: FilterBarProps) {
  const [isAdding, setIsAdding] = useState(false);
  // Wraps the button AND the popover: a click on either is not an "outside" click.
  const anchorRef = useRef<HTMLDivElement>(null);

  const active = definitions.filter((def) => isFilled(values[def.key]));
  const available = definitions.filter((def) => !isFilled(values[def.key]));

  function remove(key: string) {
    // Never mutate props/state: build a NEW object without `key`.
    const next = { ...values };
    delete next[key];
    onChange(next);
  }

  return (
    <div className={styles.bar}>
      <div ref={anchorRef} className={styles.anchor}>
        <button
          type="button"
          className={styles.addButton}
          aria-expanded={isAdding}
          disabled={available.length === 0}
          onClick={() => setIsAdding((open) => !open)}
        >
          + Add filter
        </button>
        {isAdding && (
          <AddFilterPopover
            definitions={available}
            containerRef={anchorRef}
            onApply={(key, value) => {
              onChange({ ...values, [key]: value });
              setIsAdding(false);
            }}
            onClose={() => setIsAdding(false)}
          />
        )}
      </div>

      <ul className={styles.chips} aria-label="Active filters">
        {active.map((def) => (
          <li key={def.key} className={styles.chip}>
            <span>{formatChip(def, values[def.key]!)}</span>
            <button
              type="button"
              className={styles.chipRemove}
              aria-label={`Remove ${def.label} filter`}
              onClick={() => remove(def.key)}
            >
              ×
            </button>
          </li>
        ))}
      </ul>

      <button
        type="button"
        className={styles.clearButton}
        disabled={active.length === 0}
        onClick={() => onChange({})}
      >
        Clear all
      </button>
    </div>
  );
}

interface PopoverProps {
  definitions: FilterDef[];
  containerRef: RefObject<HTMLDivElement | null>;
  onApply: (key: string, value: FilterValue) => void;
  onClose: () => void;
}

function AddFilterPopover({ definitions, containerRef, onApply, onClose }: PopoverProps) {
  const [key, setKey] = useState('');
  const [value, setValue] = useState<FilterValue>('');
  const def = definitions.find((d) => d.key === key);

  // Close on Escape or on a click outside the popover. The effect subscribes to
  // document events and its cleanup function unsubscribes when the popover unmounts.
  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') onClose();
    }
    function onPointerDown(event: MouseEvent) {
      if (!containerRef.current?.contains(event.target as Node)) onClose();
    }
    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('mousedown', onPointerDown);
    return () => {
      document.removeEventListener('keydown', onKeyDown);
      document.removeEventListener('mousedown', onPointerDown);
    };
  }, [containerRef, onClose]);

  function chooseFilter(nextKey: string) {
    setKey(nextKey);
    const nextDef = definitions.find((d) => d.key === nextKey);
    setValue(nextDef ? emptyValue(nextDef) : ''); // each filter type starts empty
  }

  return (
    <div className={styles.popover} role="dialog" aria-label="Add filter">
      <form
        onSubmit={(event) => {
          event.preventDefault(); // stop the browser's default full-page form submit
          if (def && isFilled(value)) onApply(def.key, value);
        }}
      >
        <Field label="Filter">
          {(id) => (
            // Controlled input: React state is the single source of truth for its value.
            <select id={id} autoFocus value={key} onChange={(e) => chooseFilter(e.target.value)}>
              <option value="">Choose a filter…</option>
              {definitions.map((d) => (
                <option key={d.key} value={d.key}>
                  {d.label}
                </option>
              ))}
            </select>
          )}
        </Field>

        {def && <ValueEditor def={def} value={value} onChange={setValue} />}

        <div className={styles.popoverActions}>
          <button type="button" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className={styles.primary} disabled={!def || !isFilled(value)}>
            Apply
          </button>
        </div>
      </form>
    </div>
  );
}

interface ValueEditorProps {
  def: FilterDef;
  value: FilterValue;
  onChange: (value: FilterValue) => void;
}

/** Renders the right input(s) for the filter type. */
function ValueEditor({ def, value, onChange }: ValueEditorProps) {
  if (def.type === 'text') {
    return (
      <Field label="Value">
        {(id) => (
          <input
            id={id}
            type={def.inputType ?? 'text'}
            value={value as string}
            onChange={(e) => onChange(e.target.value)}
          />
        )}
      </Field>
    );
  }
  if (def.type === 'select') {
    return (
      <Field label="Value">
        {(id) => (
          <select id={id} value={value as string} onChange={(e) => onChange(e.target.value)}>
            <option value="">Choose…</option>
            {def.options.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        )}
      </Field>
    );
  }
  // numberRange and dateRange: two inputs, either may be left empty.
  const range = value as RangeValue;
  const isNumber = def.type === 'numberRange';
  const inputType = isNumber ? 'number' : 'date';
  // min/step only make sense for numbers (step="any" allows decimals such as prices).
  const numberProps = isNumber ? { min: 0, step: 'any' } : {};
  const [minLabel, maxLabel] = isNumber ? ['Min', 'Max'] : ['From', 'To'];
  return (
    <div className={styles.range}>
      <Field label={minLabel}>
        {(id) => (
          <input
            id={id}
            type={inputType}
            {...numberProps}
            value={range.min}
            onChange={(e) => onChange({ ...range, min: e.target.value })}
          />
        )}
      </Field>
      <Field label={maxLabel}>
        {(id) => (
          <input
            id={id}
            type={inputType}
            {...numberProps}
            value={range.max}
            onChange={(e) => onChange({ ...range, max: e.target.value })}
          />
        )}
      </Field>
    </div>
  );
}

/**
 * A label + control pair. useId() creates an id that is unique on the page, and
 * <label htmlFor={id}> links the label to the control: clicking the label focuses it, and
 * screen readers (and tests) find the control by its label text.
 * `children` is a function ("render prop") so we can hand the generated id to the control.
 */
function Field({ label, children }: { label: string; children: (id: string) => ReactNode }) {
  const id = useId();
  return (
    <div className={styles.field}>
      <label htmlFor={id}>{label}</label>
      {children(id)}
    </div>
  );
}
