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

## Database

Local runs use SQLite and create missing tables at startup (`DB_AUTO_CREATE=true`).
For a real database, turn that off and run the migrations instead:

```
uv run alembic upgrade head
```

## Jobs API

Capture a job from pasted text, the browser extension or an email alert:

```
POST /jobs
{"raw_text": "...", "url": "https://www.upwork.com/jobs/..._~01abc/", "title": null, "platform": null}
```

- `201` with the new job, or `200` with the existing one when the same posting was
  already captured. Duplicates are matched on a hash of the normalised text (case,
  whitespace and "posted 2 hours ago" style lines ignored) or on the canonical link.
- `platform` is detected from the link host, then from text cues ("Connects to submit",
  "Easy Apply"), and falls back to `other`.
- `url` is kept as sent; `canonical_url` drops tracking params and collapses Upwork and
  LinkedIn links to the job id.

List and fetch:

```
GET /jobs?platform=upwork&q=django api&since=2026-12-01&until=2026-12-08&limit=20&offset=0
GET /jobs/{id}
```

The list is newest first (or `sort=last_seen` to float up jobs that keep reappearing in
alerts) and returns `{items, total, limit, offset}`. `q` matches every word against the
title and text. `limit` is 1-100.
