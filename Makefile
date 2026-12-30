VIRTUAL_ENV := .venv
PYTHON := $(VIRTUAL_ENV)/bin/python

$(PYTHON):
	@echo "Setting up virtual environment..."
	@python3 -m venv $(VIRTUAL_ENV)

.PHONY: init
init: $(PYTHON)
	@echo "Virtual environment ready."

.PHONY: install
install: $(PYTHON)
	@$(PYTHON) -m pip install --quiet --upgrade pip
	@$(PYTHON) -m pip install --quiet -e ".[dev]"

.PHONY: dev
dev: $(PYTHON)
	@$(PYTHON) -m uvicorn app.main:app --reload

.PHONY: test
test: $(PYTHON)
	@$(PYTHON) -m pytest

.PHONY: lint
lint: $(PYTHON)
	@$(PYTHON) -m ruff check .
	@$(PYTHON) -m ruff format --check .

.PHONY: format
format: $(PYTHON)
	@$(PYTHON) -m ruff check --fix .
	@$(PYTHON) -m ruff format .
