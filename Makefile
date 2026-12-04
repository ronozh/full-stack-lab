# One-word commands for everyday tasks. Run `make help` to list them.
# Everything runs inside Docker, so the only thing you need installed is Docker (+ make).

COMPOSE := docker compose
BACKEND := $(COMPOSE) run --rm backend
FRONTEND := $(COMPOSE) run --rm --no-deps frontend

.DEFAULT_GOAL := help
.PHONY: help up down logs ps migrate seed-small seed-full psql \
        test test-backend test-backend-unit test-backend-api test-backend-integration \
        test-frontend test-e2e lint format

help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-26s\033[0m %s\n", $$1, $$2}'

.env:
	cp .env.example .env
	@echo "Created .env from .env.example"

# ------------------------------------------------------------------ stack
up: .env ## Build and start db, db-test, backend, frontend (waits until healthy)
	$(COMPOSE) up -d --build --wait db db-test backend frontend

down: ## Stop the stack (data in the named volume is kept)
	$(COMPOSE) down

logs: ## Follow logs of all services
	$(COMPOSE) logs -f

ps: ## Show running services
	$(COMPOSE) ps

# ------------------------------------------------------------------ database
migrate: ## Apply Alembic migrations to the dev database
	$(BACKEND) alembic upgrade head

seed-small: migrate ## Seed the dev DB with the SMALL data set (50 / 50 / 2,000)
	$(BACKEND) python -m app.seed --scale small

seed-full: migrate ## Seed the dev DB with the FULL data set (1,000 / 1,000 / 1,000,000)
	$(BACKEND) python -m app.seed --scale full

psql: ## Open a psql shell on the dev database
	$(COMPOSE) exec db sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

# ------------------------------------------------------------------ tests
test-backend-unit: .env ## Backend unit tests (pure logic, no DB)
	$(COMPOSE) run --rm --no-deps backend pytest tests/unit

test-backend-api: .env ## Backend API tests (TestClient, no DB)
	$(COMPOSE) run --rm --no-deps backend pytest tests/api

test-backend-integration: .env ## Backend integration tests (real Postgres: db-test)
	$(COMPOSE) up -d --wait db-test
	$(COMPOSE) run --rm --no-deps backend pytest tests/integration

test-backend: test-backend-unit test-backend-api test-backend-integration ## All backend tests

test-frontend: .env ## Frontend unit tests (Vitest + React Testing Library)
	$(FRONTEND) sh -c "npm install --no-audit --no-fund --silent && npm test"

test-e2e: up ## E2E tests (Playwright). WARNING: re-seeds the dev DB with the SMALL data set
	$(MAKE) seed-small
	$(COMPOSE) --profile e2e run --rm e2e

test: test-backend test-frontend test-e2e ## Run every test layer

# ------------------------------------------------------------------ code quality
lint: .env ## ruff + ESLint + Prettier check + TypeScript typecheck
	$(COMPOSE) run --rm --no-deps backend sh -c "ruff check . && ruff format --check ."
	$(FRONTEND) sh -c "npm install --no-audit --no-fund --silent && npm run lint && npm run format:check && npm run typecheck"

format: .env ## Auto-format backend (ruff) and frontend (Prettier)
	$(COMPOSE) run --rm --no-deps backend sh -c "ruff check --fix . && ruff format ."
	$(FRONTEND) sh -c "npm install --no-audit --no-fund --silent && npm run format"
