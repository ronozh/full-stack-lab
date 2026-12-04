# Data Grid Admin — full-stack learning project

A small e-commerce admin backend with three server-paginated data grids that share one UX
pattern but use different pagination strategies depending on data size:

| Page         | Rows (full seed) | Pagination      |
| ------------ | ---------------- | --------------- |
| Products     | 1,000            | OFFSET          |
| Users        | 1,000            | OFFSET          |
| Transactions | 1,000,000        | KEYSET (cursor) |

**Stack:** React 19 + TypeScript + Vite + React Router + AG Grid Community (plain CSS / CSS Modules) ·
FastAPI + SQLAlchemy 2 + Pydantic 2 + Alembic · PostgreSQL 19 · Docker Compose ·
pytest, Vitest + React Testing Library, Playwright.

📘 **Start with the learning guide: [`docs/guide.html`](docs/guide.html)** (open it in a browser).
It explains the architecture, the life of a request, React/TypeScript/CSS basics as used here,
backend layering, migrations, Docker, OFFSET vs KEYSET with real `EXPLAIN ANALYZE` numbers,
and TDD. It also walks you through adding a fourth page.

## Quick start

Requirements: Docker (with Compose v2) and `make`.

```bash
cp .env.example .env     # adjust ports if 5432/5433/8000/5173 are taken
make up                  # build + start db, db-test, backend, frontend
make seed-small          # migrate + 50 users / 50 products / 2,000 transactions
# or: make seed-full     # migrate + 1,000 / 1,000 / 1,000,000 (~10 s)
```

- App: http://localhost:5173
- API docs (Swagger): http://localhost:8000/docs

## Tests

| Command                         | Layer                                                     |
| ------------------------------- | --------------------------------------------------------- |
| `make test-backend-unit`        | pytest: pure logic (cursors, filters, sort whitelist)     |
| `make test-backend-api`         | pytest + TestClient: status codes, validation, shapes     |
| `make test-backend-integration` | pytest against the real `db-test` PostgreSQL              |
| `make test-frontend`            | Vitest + React Testing Library                            |
| `make test-e2e`                 | Playwright against the running stack (re-seeds **small**) |
| `make test`                     | all of the above                                          |
| `make lint` / `make format`     | ruff, ESLint, Prettier, TypeScript                        |

Run `make help` to list every command.

## Project layout

```
backend/    FastAPI app (routers → services → repositories), Alembic, seed, tests
frontend/   React SPA (layout, components, hooks, pages), Vitest tests
e2e/        Playwright tests (run in their own container)
docs/       guide.html
```

Out of scope for now: auth, editing, production deployment, CI.
