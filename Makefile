.PHONY: install dev test lint fmt seed demo

install:
	cd backend && uv sync --extra dev

dev:
	cd backend && uv run uvicorn app.main:app --reload --port 8000

test:
	cd backend && uv run pytest

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy

fmt:
	cd backend && uv run ruff check . --fix && uv run ruff format .

seed:
	cd backend && DEMO_MODE=true uv run python -m app.seed

demo:
	docker compose up --build
