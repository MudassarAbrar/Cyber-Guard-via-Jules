.PHONY: install test lint format clean check

install:
	poetry install

test:
	poetry run pytest tests/

lint:
	poetry run mypy src/ tests/
	poetry run black --check src/ tests/
	poetry run isort --check-only src/ tests/

format:
	poetry run black src/ tests/
	poetry run isort src/ tests/

check: lint test

clean:
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf dist/
	rm -rf build/
