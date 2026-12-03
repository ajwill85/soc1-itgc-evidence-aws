# Fixtures-mode tasks for soc1-itgc-evidence-aws.
# Run `make setup` once, and `make install-opa` once on linux/amd64.
# `make all` runs lint, validate, test, and policy.
# There is no teardown-check target yet. See docs/cost-and-teardown.md.

.DEFAULT_GOAL := all

VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
RUFF := $(VENV)/bin/ruff
ITGC := $(VENV)/bin/itgc
PYTEST := $(VENV)/bin/pytest
OPA ?= opa
POLICY_DIR := policies
COVERAGE_MIN := 90

# scripts/install-opa.sh installs the binary here.
export PATH := $(HOME)/.local/bin:$(PATH)

.PHONY: setup lint validate test policy install-opa all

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

install-opa:
	./scripts/install-opa.sh

# `opa fmt --diff` prints a diff and exits 0 on OPA 1.23.0. `--fail` is what
# turns a diff into a non-zero exit. Coverage is non-test Rego, minimum 90%.
policy:
	$(OPA) check --strict $(POLICY_DIR)
	$(OPA) fmt --diff --fail $(POLICY_DIR)
	$(OPA) test -v $(POLICY_DIR)
	$(OPA) test --coverage --format=json $(POLICY_DIR) > /tmp/itgc-policy-coverage.json
	python3 scripts/check_policy_coverage.py $(COVERAGE_MIN) < /tmp/itgc-policy-coverage.json > /tmp/itgc-policy-coverage.txt
	@cat /tmp/itgc-policy-coverage.txt
	$(ITGC) policy

all: lint validate test policy
