# GigPilot roadmap

Each day is one working session. The daily runner picks the first unchecked day, builds it, ticks it, and pushes.

- [x] **Day 1, scaffold:** monorepo (`backend/`, `web/`, `extension/`, `docs/`), FastAPI app factory + `/health`, pydantic-settings config, logging, pytest + ruff + pre-commit, GitHub Actions CI, `.env.example`, MIT license, README, `docs/architecture.md` with a mermaid flow.
- [x] **Day 2, LLM layer + data model:** LiteLLM wrapper with provider/model from settings, retries, timeouts and a fake provider for tests. SQLModel models Job, Client, Proposal, ProfileItem. DB session + Alembic migrations. Tests.
- [x] **Day 3, job ingestion API:** `POST /jobs` (raw text + optional URL), platform detection, URL normaliser, content-hash dedupe, `GET /jobs` with filters and pagination. Tests. Also `GET /jobs/{id}`, link-based dedupe, `seen_count`/`last_seen_at` and a `last_seen` sort. Nothing deferred.
- [x] **Day 4, job parser:** LLM structured extraction to `ParsedJob` (budget, skills, duration, level, client stats). Regex pre-pass for cheap fields. Fixture tests with the fake LLM. Also `POST /jobs/{id}/parse`, parsed fields stored on the job, and `PARSE_ON_INGEST`. Deferred: live-provider extraction untested without an API key.
- [x] **Day 5, portfolio ingestion:** upload CV PDF, markdown project notes and GitHub repo READMEs. Chunking + embeddings into local Chroma. `GET /profile/search`. Tests. Also `GET /profile/items` and `DELETE /profile/items/{id}`; re-adding the same CV, note or repo replaces it. Default embedder is an offline hash embedder (`EMBEDDING_PROVIDER=hash`); real embeddings go through LiteLLM. Deferred: live embedding provider and live GitHub fetch untested without keys/network.
- [x] **Day 6, LangGraph v1:** ingest -> parse -> score graph with an explainable rubric (skill fit, budget, client quality, competition, each 0-10 with a reason). `POST /jobs/{id}/analyze`. Tests. Rubric is rule-based (no LLM call in scoring); the parse node uses the LLM only when configured. Nothing deferred.
- [x] **Day 7, red-flag detector:** rules + LLM node for scam signals (off-platform contact, Telegram/WhatsApp asks, upfront payment, unpaid tests, crypto). Severity levels, 15+ fixtures. Tests. Red flags run inside the analyze graph and are stored on the job (`red_flags`). Deferred: live-provider LLM pass untested without an API key.
- [x] **Day 8, proposal writer:** portfolio RAG picks the 2-3 most relevant projects and writes the proposal (hook, proof, plan, question) with length/tone settings. Saved as a draft. Tests. Endpoints: `POST/GET /jobs/{id}/proposals`. Deferred: live-provider writing untested without an API key.
- [x] **Day 9, critic + reviser loop:** critic scores specificity, relevance, clich�s and length, and the reviser improves the draft. Max 2 loops. Tests. Rule critic (offline) merged with an LLM critic; `?refine=false` and `REFINE_PROPOSALS` switch it off. Deferred: live-provider critic untested without an API key.
- [x] **Day 10, Roman-Urdu mode:** brief in Roman Urdu/Urdu ? English proposal, plus a "job explained in simple Urdu" summary. Language detection. Tests. Also `POST /jobs/{id}/explain` and a `brief` option on proposals. Deferred: live-provider Urdu output untested without an API key.
- [x] **Day 11, interview prep + e2e:** likely client questions + clarifying questions node. End-to-end test from raw job text to final proposal. Endpoint: `POST /jobs/{id}/prep`. Deferred: live-provider prep untested without an API key.
- [x] **Day 12, dashboard skeleton:** Next.js 15 + Tailwind + shadcn/ui in `web/`. Job list with score badges and filters, API client. Job list is server-rendered; search, platform and sort go to the API, min score and hide-high-red-flags filter client-side. shadcn-style components are hand-written (no CLI). Web CI job added. Nothing deferred.
- [ ] **Day 13, job detail page:** score breakdown chart, red flags, parsed fields, proposal editor with regenerate.
- [ ] **Day 14, approval queue:** proposal statuses (draft/approved/sent/replied/hired/lost), transitions API + UI, copy-to-clipboard.
- [ ] **Day 15, Chrome extension:** MV3 "Capture job" button for Upwork/LinkedIn/Fiverr pages that posts to the local API. Options page.
- [ ] **Day 16, email alerts parser:** Gmail API OAuth (local), poll job-alert emails, extract, dedupe, ingest. Tests with sample emails.
- [ ] **Day 17, analytics:** win rate, reply rate by niche, connects ROI, earnings in PKR. API + dashboard charts.
- [ ] **Day 18, notifications:** Telegram alerts for jobs scoring 8+ with no high red flags. Toggle in settings. Mocked tests.
- [ ] **Day 19, cost tracking + caching:** tokens/cost per LLM call, daily cost endpoint, prompt cache, dashboard widget.
- [ ] **Day 20, Docker + demo mode:** Dockerfiles, docker-compose with a Chroma volume, seed script, `DEMO_MODE` with the fake LLM.
- [ ] **Day 21, quality pass:** coverage, mypy, web CI (lint/build), end-to-end bug fixes.
- [ ] **Day 22, docs + release:** final README with screenshots/GIF, architecture diagram, deploy guide, CHANGELOG, tag `v1.0.0`.
