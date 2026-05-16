.PHONY: help install dev-install test lint format migrate run shell collectstatic clean

help:
	@echo "Available commands:"
	@echo "  make install           - Install dependencies"
	@echo "  make dev-install       - Install dependencies including dev tools"
	@echo "  make migrate           - Run database migrations"
	@echo "  make run               - Run development server"
	@echo "  make test              - Run tests"
	@echo "  make lint              - Run code linting (flake8)"
	@echo "  make format            - Format code with black and isort"
	@echo "  make shell             - Open Django shell"
	@echo "  make collectstatic     - Collect static files"
	@echo "  make clean             - Clean up generated files"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install black flake8 isort pytest pytest-django

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	pytest

lint:
	flake8 . --exclude=.venv,migrations
	black --check .
	isort --check-only .

format:
	black .
	isort .

shell:
	python manage.py shell

collectstatic:
	python manage.py collectstatic --noinput

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -delete
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/
