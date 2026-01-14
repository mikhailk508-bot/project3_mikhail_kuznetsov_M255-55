.PHONY: install project build publish package-install lint test clean

install:
	poetry install

project: install
	poetry run python main.py

build:
	poetry build

publish: build
	poetry publish

package-install:
	pip install dist/*.tar.gz

lint:
	poetry run ruff check .
	poetry run ruff format --check .

format:
	poetry run ruff format .

test:
	poetry run pytest tests/ -v

clean:
	rm -rf build dist *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

run: project

all: clean install lint test project
