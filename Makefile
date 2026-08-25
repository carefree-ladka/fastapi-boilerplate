.PHONY: install dev db-up db-down migrate upgrade downgrade test lint format

# Prefer the `docker compose` plugin, fall back to the standalone `docker-compose`.
COMPOSE := $(shell docker compose version >/dev/null 2>&1 && echo "docker compose" || echo "docker-compose")

install:
	python -m venv .venv && .venv/bin/pip install -U pip && .venv/bin/pip install -e ".[dev]"

dev:
	uvicorn app.main:app --reload

db-up:
	$(COMPOSE) up -d

db-down:
	$(COMPOSE) down

# usage: make migrate m="create users table"
migrate:
	alembic revision --autogenerate -m "$(m)"

upgrade:
	alembic upgrade head

downgrade:
	alembic downgrade -1

test:
	pytest -q

lint:
	ruff check .

format:
	ruff format . && ruff check --fix .
