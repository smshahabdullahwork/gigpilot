# GigPilot

[![CI](https://github.com/smshahabdullahwork/gigpilot/actions/workflows/ci.yml/badge.svg)](https://github.com/smshahabdullahwork/gigpilot/actions/workflows/ci.yml)

AI copilot for freelancers: captures jobs from Upwork, Fiverr and LinkedIn, scores them, flags scams, and drafts proposals from your own portfolio.

## Why

Freelancers in Pakistan spend hours scrolling job boards and writing proposals that never get read, while scam postings waste even more time. Upwork's RSS feeds are gone, and scraping the sites breaks their terms of service. So GigPilot captures jobs the safe way: a browser extension that reads pages you are already viewing, plus parsing of email alerts.

## Features

- Job capture from Upwork, Fiverr and LinkedIn (Chrome extension, Gmail alerts, or paste)
- Job scoring against your own portfolio, with a reason for every score
- Scam and red-flag detection with low, medium and high severity
- Proposal drafts grounded in your own projects, checked by a critic and revised up to twice
- Roman-Urdu briefs, a job explained in simple Urdu, and interview prep
- Approval queue: nothing is marked sent until you approve it
- Analytics: win rate, reply rate by niche, connects ROI, earnings in PKR
- Telegram alerts for strong jobs, LLM cost tracking and a prompt cache
- Demo mode that runs with no API key

## Tech stack

Python, FastAPI, LangGraph, Chroma, Next.js, Chrome MV3 extension. LLM provider is configurable (Gemini, Groq, Anthropic, OpenAI).

## How it works

```mermaid
flowchart LR
    A[Capture<br/>extension / email / paste] --> B[Parse]
    B --> C[Score]
    C --> D[Red-flag check]
    D --> E[Proposal writer]
    E --> F[Critic]
    F -- needs work --> E
    F --> G[Human approval]
```

More detail in [docs/architecture.md](docs/architecture.md).

## Quick start (backend)

Install [uv](https://docs.astral.sh/uv/) first.

Windows (PowerShell):

```powershell
cd backend
uv sync --extra dev
uv run uvicorn app.main:app --reload
# or from the repo root: .\tasks.ps1 dev
```

Mac / Linux:

```bash
cd backend
uv sync --extra dev
uv run uvicorn app.main:app --reload
# or from the repo root: make dev
```

Check it: http://127.0.0.1:8000/health

## Demo with Docker

No API key needed. Demo mode uses a built-in fake LLM and fills a fresh database with sample jobs, notes and one draft proposal:

```bash
docker compose up --build
```

Open http://localhost:3000 for the dashboard and http://localhost:8000/docs for the API. Data lives in the `gigpilot-data` volume. If port 8000 or 3000 is taken, set `API_PORT` / `WEB_PORT` (the dashboard still calls the API at `localhost:8000`, so rebuild web with `NEXT_PUBLIC_API_URL` if you move the API port). To use a real provider, put your keys in a `.env` file and run with `DEMO_MODE=false`. Without Docker, `DEMO_MODE=true` plus `make seed` (or `.\tasks.ps1 seed`) does the same locally.

## Capture extension

1. Open `chrome://extensions`, turn on Developer mode and choose "Load unpacked".
2. Select the `extension/` folder.
3. Open the extension's options page and set the API address (default `http://localhost:8000`).
4. On an Upwork, LinkedIn or Fiverr job page, click the extension and press "Capture job".

It only reads the page you are viewing, when you click. No background scraping.

## Deploying

See [docs/deploy.md](docs/deploy.md) for Docker, running without Docker, optional integrations, backups and keeping the app private.

## Project structure

```
backend/     FastAPI app, tests, config
web/         Next.js dashboard
extension/   Chrome MV3 capture extension
docs/        Architecture notes
```

## Roadmap

- [x] Project scaffold, health endpoint, tests, CI
- [x] LLM layer with a fake provider, data models and Alembic migrations
- [x] Job capture API: `POST /jobs` with platform detection and dedupe, `GET /jobs` with filters
- [x] Job parser: regex pre-pass plus LLM extraction into structured fields
- [x] Portfolio ingestion: CV PDF, markdown notes and GitHub READMEs chunked into local Chroma, `GET /profile/search`
- [ ] Next: scoring, red flags, proposals, dashboard, extension

Full plan: [docs/ROADMAP.md](docs/ROADMAP.md).

## License

MIT
