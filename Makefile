# Fixtures-mode tasks for soc1-itgc-evidence-aws.
# Run `make setup` once, then `make all` (lint, validate, test).
# There is no teardown-check target yet. See docs/cost-and-teardown.md.

.DEFAULT_GOAL := all

VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
RUFF := $(VENV)/bin/ruff
ITGC := $(VENV)/bin/itgc
PYTEST := $(VENV)/bin/pytest

.PHONY: setup lint validate test all

setup:
	python3 -m venv $(VENV)
	$(PY) -m pip install --upgrade pip
	$(PIP) install -e ".[dev]"

lint:
	$(RUFF) check .
	$(RUFF) format --check .

validate:
	$(ITGC) validate

test:
	$(PYTEST)

all: lint validate test
