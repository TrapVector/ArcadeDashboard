# Every command in CLAUDE.md. `make check` is the definition of done.
.PHONY: install dev typecheck lint format test validate api-types build e2e check

TEST_ENV := DJANGO_SETTINGS_MODULE=backend.config.test_settings

install:
	uv sync
	cd web && npm ci

# Django on 8000 and Vite on 5173, with a throwaway database. Ctrl-C stops both.
dev:
	DJANGO_DEBUG=1 uv run python -m backend.testing.with_database $(MAKE) -j2 dev-django dev-vite

.PHONY: dev-django dev-vite
dev-django:
	uv run python manage.py runserver 8000
dev-vite:
	cd web && npm run dev

typecheck:
	uv run mypy
	cd web && npm run typecheck

lint:
	uv run ruff check
	uv run ruff format --check
	cd web && npm run lint

# Fixes what `make lint` can fix by itself.
format:
	uv run ruff check --fix
	uv run ruff format
	cd web && npm run format

test:
	uv run pytest --cov
	cd web && npm run test

validate:
	uv run python scripts/validate_examples.py

# After changing the API: exports its schema and regenerates the tablets' types. Commit both.
api-types:
	$(TEST_ENV) uv run python manage.py export_openapi_schema --api backend.api.api.api --indent 2 --output web/openapi.json
	cd web && npm run api-types

build:
	cd web && npm run build

e2e: build
	cd web && npm run e2e

check: typecheck lint test validate e2e
	@echo "make check: all passed"
