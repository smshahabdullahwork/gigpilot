# GigPilot

[![CI](https://github.com/smshahabdullahwork/gigpilot/actions/workflows/ci.yml/badge.svg)](https://github.com/smshahabdullahwork/gigpilot/actions/workflows/ci.yml)

AI copilot for freelancers: captures jobs from Upwork, Fiverr and LinkedIn, scores them, flags scams, and drafts proposals from your own portfolio.

## Why

Freelancers in Pakistan spend hours scrolling job boards and writing proposals that never get read, while scam postings waste even more time. Upwork's RSS feeds are gone, and scraping the sites breaks their terms of service. So GigPilot captures jobs the safe way: a browser extension that reads pages you are already viewing, plus parsing of email alerts.

## Planned features

- Job capture from Upwork, Fiverr and LinkedIn (extension and email alerts)
- Job scoring against your skills and rates
- Scam and red-flag detection
- Proposal drafts grounded in your own portfolio
- A critic pass, then human approval before anything is sent

## Tech stack

Python, FastAPI, LangGraph, Chroma, Next.js, Chrome MV3 extension. LLM provider is configurable (Gemini, Groq, Anthropic, OpenAI).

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

## Project structure

```
backend/     FastAPI app, tests, config
web/         Next.js dashboard (placeholder)
extension/   Chrome MV3 capture extension (placeholder)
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
