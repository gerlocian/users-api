VIRTUAL_ENV := .venv
PYTHON := $(VIRTUAL_ENV)/bin/python
# Touched after a successful install; reinstalls whenever pyproject.toml changes.
INSTALLED := $(VIRTUAL_ENV)/.installed

# Local databases from compose.yaml. An exported USERS_API_DATABASE_URL (e.g. from .env) wins.
export USERS_API_DATABASE_URL ?= postgresql+psycopg://users_api:users_api@127.0.0.1:5432/users_api
TEST_DATABASE_URL := postgresql+psycopg://users_api:users_api@127.0.0.1:5432/users_api_test

$(PYTHON):
	@echo "Setting up virtual environment..."
	@python3 -m venv $(VIRTUAL_ENV)

$(INSTALLED): pyproject.toml | $(PYTHON)
	@echo "Installing dependencies..."
	@$(PYTHON) -m pip install --quiet --upgrade pip
	@$(PYTHON) -m pip install --quiet -e ".[dev]"
	@touch $(INSTALLED)

.PHONY: init
init: $(PYTHON)
	@echo "Virtual environment ready."

.PHONY: install
install: $(PYTHON)
	@rm -f $(INSTALLED)
	@$(MAKE) --no-print-directory $(INSTALLED)

.PHONY: dev
dev: $(INSTALLED)
	@$(PYTHON) -m uvicorn app.main:app --reload

.PHONY: test
test: $(INSTALLED)
	@USERS_API_STORAGE=memory $(PYTHON) -m pytest

.PHONY: test-postgres
test-postgres: $(INSTALLED) db-up
	@docker compose exec -T postgres psql -U users_api -d users_api -tAc \
		"SELECT 1 FROM pg_database WHERE datname = 'users_api_test'" | grep -q 1 \
		|| docker compose exec -T postgres createdb -U users_api users_api_test
	@USERS_API_STORAGE=postgres USERS_API_DATABASE_URL=$(TEST_DATABASE_URL) $(PYTHON) -m pytest

.PHONY: db-up
db-up:
	@docker compose up --detach --wait

.PHONY: db-down
db-down:
	@docker compose down

.PHONY: migrate
migrate: $(INSTALLED) db-up
	@$(PYTHON) -m alembic upgrade head

.PHONY: lint
lint: $(INSTALLED)
	@$(PYTHON) -m ruff check .
	@$(PYTHON) -m ruff format --check .
	@$(PYTHON) -m mypy

.PHONY: format
format: $(INSTALLED)
	@$(PYTHON) -m ruff check --fix .
	@$(PYTHON) -m ruff format .
