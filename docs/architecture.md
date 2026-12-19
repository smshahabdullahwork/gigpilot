# Architecture

GigPilot captures freelance jobs, scores them, checks for scams, and drafts proposals from the user's own portfolio. A human always approves before anything is sent.

## Components

- **Chrome extension (MV3):** captures job pages the user is viewing on Upwork, Fiverr and LinkedIn. No scraping on a server.
- **Email parser:** reads job alert emails and turns them into the same job format.
- **FastAPI backend:** the API for ingest, jobs, settings and approvals.
- **LangGraph agents:** scorer, red-flag checker, proposal writer and critic.
- **Chroma:** vector store over the user's portfolio, used to ground proposals.
- **Next.js dashboard:** review jobs, edit drafts, approve.

## Flow

```mermaid
flowchart LR
    A[Capture<br/>extension / email / paste] --> B[Parse]
    B --> C[Score]
    C --> D[Red-flag check]
    D --> E[Proposal writer]
    E --> F[Critic]
    F -- needs work, max 2 loops --> E
    F --> G[Human approval]
    G --> H[Sent, replied, hired]
    H --> I[Analytics]
```

## Ingest

Every capture source ends at `POST /jobs`. The backend:

1. Normalises the link (`app/ingest/urls.py`): drops tracking params and fragments, and
   collapses Upwork `~id` and LinkedIn numeric ids to one canonical URL.
2. Detects the platform (`app/ingest/platforms.py`) from the link host, then from text
   cues, falling back to `other`.
3. Hashes the normalised text (`app/ingest/hashing.py`), ignoring case, whitespace and
   lines that change between views ("Posted 2 hours ago", "Proposals: 5 to 10").
4. Stores a new `Job`, or bumps `seen_count` and `last_seen_at` on the existing one when
   the hash or canonical link matches (`app/services/jobs.py`).

`GET /jobs` lists jobs newest first with platform, keyword and date filters.

## Parse

`app/parsing/` turns a stored job into a `ParsedJob` (budget, skills, duration, level,
client stats, competition):

```mermaid
flowchart LR
    T[raw text] --> R[regex pre-pass]
    R -- hints --> L[LLM extraction]
    R --> M[merge: regex wins]
    L --> M
    L -- error / bad JSON --> M
    M --> J[(job.parsed)]
```

New jobs get the regex pass on capture by default; `POST /jobs/{id}/parse` adds the LLM.

## Analyze

`POST /jobs/{id}/analyze` runs a small LangGraph (`app/analysis/graph.py`):
`ingest -> parse -> score`. The parse node reuses a stored parse when there is one. The
score node (`app/analysis/rubric.py`) rates four criteria from 0 to 10, each with a reason:

| Criterion | Based on |
| --- | --- |
| skill fit | requested skills found in the uploaded portfolio text |
| budget | midpoint of the stated pay against typical hourly / fixed bands |
| client quality | payment verified, rating, total spent, hires |
| competition | proposal count shown on the posting |

Missing data scores a neutral 5 and says so. `overall` is a weighted average (skill fit
40%, client quality 25%, budget 20%, competition 15%). Results are stored on the job as
`analysis` / `analyzed_at`.

## Red flags

`app/redflags/` checks every posting for scam signals during analyze. `rules.py` holds
regex rules (messaging-app contact, off-platform pay or email, upfront fees, unpaid tests,
crypto or gift cards, ID or bank requests, too-good-to-be-true pay, urgency), each with a
severity (`low`, `medium`, `high`) and the matched text as evidence. `llm.py` asks the model
for anything the rules miss; a rule hit wins over an LLM flag with the same code, and an LLM
failure just keeps the rule flags. The report is stored on the job as `red_flags` with its
`max_severity`. Fixtures live in `tests/fixtures/redflags/` (12 scams, 6 clean postings).

## Proposals

`POST /jobs/{id}/proposals` (options: `tone` professional/friendly/concise, `length`
short/medium/long) writes a draft:

1. `app/proposals/projects.py` searches the Chroma portfolio with the job title, skills and
   text, and keeps the best chunk of the top 2-3 distinct items (CV chunks only fill gaps).
2. `prompt.py` + `writer.py` ask the LLM for JSON with `hook`, `proof`, `plan`, `question`,
   told to use only the provided projects and stay under the length's word limit.
3. The draft is saved as a `Proposal` (`status="draft"`) with its parts, tone, length and the
   projects it drew on. `GET /jobs/{id}/proposals` lists drafts newest first.

An unusable model reply returns 502 and nothing is saved.

### Critic and reviser

After writing, `refine.py` runs a critique/revise loop (disable per request with
`?refine=false`, or globally with `REFINE_PROPOSALS=false`):

1. `rule_critic.py` scores the draft 0-10 on specificity, relevance, cliches and length using
   cheap checks from `checks.py` (stock phrases, word limit, job terms mentioned). It is free and
   offline, and it lists what to fix.
2. `critic.py` asks the LLM for the same four scores and merges them, taking the harsher score per
   criterion. If the LLM critic fails, the rule critique is used alone.
3. If the average is under `CRITIC_PASS_SCORE` (8.0), `reviser.py` rewrites the draft using the
   issues. At most 2 revisions (`MAX_REVISIONS`, capped in code). A revision that does not score
   higher than the current draft is dropped and ends the loop; a reviser failure keeps the draft.
4. The saved proposal carries `critique`, `first_score` and `revisions`.

### Approval queue

Proposals move through draft -> approved -> sent -> replied -> hired, and any open one can end as lost (app/proposals/status.py). sent is only reachable from approved, so nothing is marked sent without a human approving it. POST /jobs/{id}/proposals/{pid}/status enforces this (409 otherwise) and GET /proposals?status= lists the queue across jobs.

### Capture extension

The MV3 extension in `extension/` injects `extractJob` into the active Upwork, LinkedIn or Fiverr tab (activeTab + scripting, run only on a click) and posts `{title, raw_text, url, platform}` to `POST /jobs`. Duplicates are merged by the API, so recapturing a job just bumps `seen_count`.

### Email alerts

app/alerts/ turns job-alert emails into jobs. A source (GmailSource, or FakeAlertSource in tests) yields AlertEmails; message.py decodes Gmail API payloads and html.py flattens HTML. parser.py splits a digest on its "View job" lines into one JobCreate per block, drops unsubscribe boilerplate, picks the platform from the sender and pairs job links only when counts match. poll.py feeds each job through ingest_job, so the content-hash and link dedupe apply and repeats only bump seen_count.

POST /alerts/poll polls Gmail (503 unless GMAIL_ENABLED and the OAuth credentials are set). POST /alerts/email ingests an email you paste in, with no Gmail needed. Gmail access uses a refresh token with the read-only scope; the one-time consent flow is done outside the app.

### Analytics

`GET /analytics` (filters: `days`, `platform`) reports on proposals that were actually sent. Status changes stamp `sent_at`, `replied_at` and `closed_at`, so a proposal lost after a reply still counts as replied. `PUT /jobs/{id}/proposals/{pid}/outcome` records connects spent (prefilled from the posting on send) and money earned (hired only).

- `app/analytics/niches.py` maps the parser's skills to niches; the job title decides, the skill list is the fallback.
- `records.py` reduces each sent proposal to plain facts and `metrics.py` holds pure functions over them: outcomes, niches, connects ROI and earnings per month.
- Money is stored in the currency the client paid and converted with `PKR_RATES` when read. These are fixed values you maintain, not a live feed. A currency with no rate is listed in `unconverted`, never silently dropped.
- ROI only counts proposals with connects recorded, so free platforms do not inflate it.

Proposals from before this existed fall back to their status and creation date. Old lost ones are skipped because nothing says whether they were sent.

## Notifications

When a job is analysed (`POST /jobs/{id}/analyze`), `app/services/notifications.py` may send one Telegram message. A job qualifies when its overall score is at least `NOTIFY_MIN_SCORE` (default 8) and the scam check found no high severity flag (`app/notifications/rules.py`).

- Off by default. Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`, then switch it on with `TELEGRAM_ENABLED=true` or at runtime with `PUT /settings/notifications` (the stored toggle wins over the env value). `POST /settings/notifications/test` sends a test message.
- `notified_at` is set after a successful send, so re-analysing a job never alerts twice.
- A Telegram outage never fails analysis: the error is logged and `notified_at` stays empty so a later analysis can retry.
- Tests use a mocked transport; the live Bot API is not called.

## Cost tracking and caching

Every request through `LLMClient` (`app/llm/client.py`) is logged to the `llm_call` table by `get_llm_client`: model, prompt and completion tokens, USD cost and whether the answer came from the cache.

- Tokens come from the provider's `usage` when it reports one, otherwise they are estimated from the text length (about 4 characters per token). Cost is `LLM_PRICES` (USD per million tokens, `[input, output]`, keyed by `provider/model`); models without a price cost 0, which also covers the fake LLM.
- The prompt cache (`app/llm/cache.py`) stores answers in `llm_cache_entry`, keyed by a hash of model, system prompt and prompt, and expires them after `LLM_CACHE_TTL_HOURS`. A hit skips the provider and is logged as a free call. Failed calls are never cached. Turn it off with `LLM_CACHE_ENABLED=false`.
- Logging problems are swallowed with a warning, so they never break a request.
- `GET /costs/daily?days=7` returns one entry per UTC day (quiet days included) with calls, cached calls, tokens and cost, plus totals and today's cost. The Settings page shows it as a small widget.

## Demo mode and Docker

`DEMO_MODE=true` makes `get_llm_client` return a client backed by `FakeProvider(demo_reply)` (`app/llm/demo.py`). `demo_reply` looks at the system prompt and returns a canned JSON answer for the matching task (parser, red flags, proposal writer, critic, reviser, prep, Urdu explanation), so every endpoint works offline. Costs are 0 and the model shows as `fake/demo`.

- On startup in demo mode the app calls `seed_if_empty` (`app/seed/run.py`): sample portfolio notes, four sample jobs (one scam) that are ingested and analyzed through the normal services, and one refined draft proposal. A database that already has any job is left alone.
- `python -m app.seed` runs the same seeding by hand; notes replace themselves and jobs dedupe, so it is safe to repeat.
- `docker-compose.yml` runs `api` (port 8000) and `web` (port 3000), with the SQLite file and the Chroma index in the `gigpilot-data` volume mounted at `/data`. `web` shares the `api` network namespace so server-rendered pages and the browser both reach the API at `localhost:8000`. A `seed` profile service re-runs seeding on demand.
