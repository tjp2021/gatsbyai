.PHONY: install test test-integration test-e2e lint run clean

install:
	pip install -e ".[dev]"

test:
	pytest tests/unit -v

test-integration:
	pytest tests/integration -v

test-e2e:
	pytest tests/e2e -v -m e2e

test-all:
	pytest tests/ -v

lint:
	ruff check src tests
	mypy src

format:
	ruff format src tests

run:
	python -m src.main

clean:
	rm -rf outputs/research/*
	rm -rf outputs/drafts/*
	rm -rf outputs/final/*
	rm -rf outputs/traces/*
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf .mypy_cache .coverage htmlcov
