# GigPilot backend

FastAPI service for GigPilot. Python 3.11+.

## Setup (uv, recommended)

```powershell
cd backend
uv sync --extra dev
uv run uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health or http://127.0.0.1:8000/docs.

## Setup (plain pip)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Checks

```
uv run pytest              # tests, fails under 80% coverage
uv run ruff check .
uv run ruff format --check .
```

## Config

Copy `.env.example` to `backend/.env` and fill in what you need. All values have defaults except API keys.
