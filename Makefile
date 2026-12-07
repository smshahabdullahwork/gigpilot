.PHONY: install dev test lint fmt

install:
	cd backend && uv sync --extra dev

dev:
	cd backend && uv run uvicorn app.main:app --reload --port 8000

test:
	cd backend && uv run pytest

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .

fmt:
	cd backend && uv run ruff check . --fix && uv run ruff format .
