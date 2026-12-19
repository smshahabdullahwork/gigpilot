# Changelog

All notable changes to GigPilot are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] - 2026-12-19

First release.

### Capture
- `POST /jobs` with platform detection, link normalising and content-hash dedupe; `GET /jobs` with filters, sorting and pagination.
- Chrome MV3 extension that captures the job page you are viewing on Upwork, LinkedIn or Fiverr.
- Gmail job-alert polling and `POST /alerts/email` for pasted alert emails.

### Analysis
- Job parser: regex pre-pass plus LLM extraction into budget, skills, duration, level and client stats.
- LangGraph analyze pipeline with an explainable 0-10 rubric (skill fit, budget, client quality, competition).
- Red-flag detector with rule and LLM passes and low/medium/high severity.

### Proposals
- Portfolio ingestion (CV PDF, markdown notes, GitHub READMEs) into a local Chroma index with `GET /profile/search`.
- Proposal writer grounded in your own projects, with tone and length options.
- Critic and reviser loop (at most 2 revisions).
- Roman-Urdu briefs and a "job explained in simple Urdu" summary.
- Interview prep: likely client questions and clarifying questions.
- Approval queue: draft, approved, sent, replied, hired or lost. Nothing is marked sent without approval.

### Dashboard and tooling
- Next.js dashboard: job list, job detail with score chart and proposal editor, approval queue, analytics and settings.
- Analytics: win rate, reply rate by niche, connects ROI, earnings in PKR.
- Telegram alerts for strong jobs with no high red flags.
- LLM cost tracking, a daily cost endpoint and a prompt cache.
- Docker Compose setup and a demo mode with a built-in fake LLM, so it runs without an API key.
- CI with ruff, mypy, pytest, web lint/build/tests and extension tests.

### Known limits
- Live provider calls (LLM, embeddings, GitHub, Gmail, Telegram) are tested with mocks and fakes only.
- PKR exchange rates are fixed values set in `PKR_RATES`.
- The extension's per-site selectors may drift as the job sites change.
