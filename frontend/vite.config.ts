// Vite = dev server (instant hot reload) + production bundler.
// Importing defineConfig from "vitest/config" lets the same file also configure Vitest.
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // The E2E container reaches this server by its Compose service name "frontend".
    allowedHosts: ['frontend'],
    // The proxy forwards /api/* to FastAPI, so the browser only talks to ONE origin
    // (no CORS setup needed). Inside Docker the target is http://backend:8000.
    proxy: {
      '/api': process.env.API_PROXY_TARGET ?? 'http://localhost:8000',
    },
  },
  test: {
    environment: 'jsdom', // a fake browser DOM implemented in Node.js
    setupFiles: ['./src/test/setup.ts'],
    css: { modules: { classNameStrategy: 'non-scoped' } },
  },
});
