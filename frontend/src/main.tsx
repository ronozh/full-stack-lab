// Entry point: find the <div id="root"> in index.html and let React render into it.
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';

createRoot(document.getElementById('root')!).render(
  // StrictMode runs extra development-only checks (e.g. it mounts effects twice to
  // surface missing cleanup). It has no effect in production builds.
  <StrictMode>
    <App />
  </StrictMode>,
);
