VIRTUAL_ENV := .venv
PYTHON := $(VIRTUAL_ENV)/bin/python
# Touched after a successful install; reinstalls whenever pyproject.toml changes.
INSTALLED := $(VIRTUAL_ENV)/.installed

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
	@$(PYTHON) -m pytest

.PHONY: lint
lint: $(INSTALLED)
	@$(PYTHON) -m ruff check .
	@$(PYTHON) -m ruff format --check .

.PHONY: format
format: $(INSTALLED)
	@$(PYTHON) -m ruff check --fix .
	@$(PYTHON) -m ruff format .
