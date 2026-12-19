# RoadWatch API developer commands. Run from apps/api.
VENV   ?= .venv
PY     := $(VENV)/bin/python
BIN    := $(VENV)/bin
PYTHON ?= python3.12

.PHONY: help install run test lint typecheck format migrate makemigration downgrade check-migrations seed security lock check-lock

help:  ## List commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install:  ## Create .venv with the locked app + dev dependencies (uses uv if available)
	@if command -v uv >/dev/null 2>&1; then \
		uv venv --python $(PYTHON) $(VENV) && \
		uv pip sync --python $(PY) --require-hashes requirements-dev.lock && \
		uv pip install --python $(PY) --no-deps -e .; \
	else \
		$(PYTHON) -m venv $(VENV) && \
		$(PY) -m pip install --require-hashes --no-deps -r requirements-dev.lock && \
		$(PY) -m pip install --no-deps -e .; \
	fi

lock:  ## Re-resolve the hashed lock files after changing dependencies in pyproject.toml
	uv pip compile pyproject.toml $(LOCK_FLAGS) -o requirements.lock
	uv pip compile pyproject.toml --extra dev $(LOCK_FLAGS) -o requirements-dev.lock

check-lock:  ## Fail if the lock files do not match pyproject.toml (CI)
	uv pip compile pyproject.toml $(LOCK_FLAGS) -o requirements.lock --quiet
	uv pip compile pyproject.toml --extra dev $(LOCK_FLAGS) -o requirements-dev.lock --quiet
	git diff --exit-code -- requirements.lock requirements-dev.lock

# --universal: one lock for every OS/CPU (x86-64 servers, ARM laptops).
# Bump versions on purpose with: make lock LOCK_FLAGS_EXTRA=--upgrade
LOCK_FLAGS = --universal --generate-hashes --python-version 3.12 $(LOCK_FLAGS_EXTRA)

run:  ## Run the API with auto-reload on http://localhost:8000
	$(BIN)/uvicorn rh.main:app --reload --host 0.0.0.0 --port 8000 --no-access-log

test:  ## Run the test-suite (uses TEST_DATABASE_URL)
	$(BIN)/pytest -q

lint:  ## Lint + format check + type check (what CI runs)
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .
	$(BIN)/mypy src

typecheck:  ## mypy on the application code
	$(BIN)/mypy src

format:  ## Auto-fix lint issues and format
	$(BIN)/ruff check --fix .
	$(BIN)/ruff format .

security:  ## Security checks: bandit (medium+), pip-audit, security regression tests
	$(BIN)/bandit -r src -ll -q
	$(BIN)/pip-audit --skip-editable
	$(BIN)/pytest -q tests/security

migrate:  ## Apply all migrations to DATABASE_URL
	$(BIN)/alembic upgrade head

downgrade:  ## Roll back the last migration
	$(BIN)/alembic downgrade -1

seed:  ## Idempotently seed roles, permissions, categories, demo agency (+ admin if SEED_ADMIN_* set)
	$(PY) -m rh.seed

check-migrations:  ## Fail if models and migrations are out of sync
	$(BIN)/alembic check

makemigration:  ## Autogenerate the next sequential migration: make makemigration m="add reports"
	@test -n "$(m)" || (echo 'usage: make makemigration m="describe the change"' && exit 1)
	$(BIN)/alembic revision --autogenerate --rev-id $(NEXT_REV) -m "$(m)"

# Next 4-digit revision id (0002, 0003, ...) from the files in migrations/versions.
NEXT_REV = $(shell $(PY) -c "import pathlib,re; n=[int(m.group()) for p in pathlib.Path('migrations/versions').glob('*.py') if (m:=re.match(r'\d{4}', p.name))]; print(f'{max(n, default=0)+1:04d}')")
