# RoadWatch API developer commands. Run from apps/api.
VENV   ?= .venv
PY     := $(VENV)/bin/python
BIN    := $(VENV)/bin
PYTHON ?= python3.12

.PHONY: help install run test lint format migrate makemigration downgrade check-migrations seed security

help:  ## List commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install:  ## Create .venv and install the app + dev dependencies (uses uv if available)
	@if command -v uv >/dev/null 2>&1; then \
		uv venv --python $(PYTHON) $(VENV) && uv pip install --python $(PY) -e '.[dev]'; \
	else \
		$(PYTHON) -m venv $(VENV) && $(PY) -m pip install -e '.[dev]'; \
	fi

run:  ## Run the API with auto-reload on http://localhost:8000
	$(BIN)/uvicorn rh.main:app --reload --host 0.0.0.0 --port 8000 --no-access-log

test:  ## Run the test-suite (uses TEST_DATABASE_URL)
	$(BIN)/pytest -q

lint:  ## Lint + format check (what CI runs)
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .

format:  ## Auto-fix lint issues and format
	$(BIN)/ruff check --fix .
	$(BIN)/ruff format .

security:  ## Security checks: bandit (medium+), pip-audit, security regression tests
	@test -x $(BIN)/bandit && test -x $(BIN)/pip-audit || \
		(echo "install the scanners: uv pip install --python $(PY) bandit pip-audit" && exit 1)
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
