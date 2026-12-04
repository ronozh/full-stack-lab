// Runs before every test file: adds DOM matchers like expect(el).toBeInTheDocument().
import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

// Unmount rendered components after each test so tests don't leak into each other.
afterEach(() => cleanup());
