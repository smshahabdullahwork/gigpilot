# Architecture

GigPilot captures freelance jobs, scores them, checks for scams, and drafts proposals from the user's own portfolio. A human always approves before anything is sent.

## Components

- **Chrome extension (MV3):** captures job pages the user is viewing on Upwork, Fiverr and LinkedIn. No scraping on a server.
- **Email parser:** reads job alert emails and turns them into the same job format.
- **FastAPI backend:** the API for ingest, jobs, settings and approvals.
- **LangGraph agents:** scorer, red-flag checker, proposal writer and critic.
- **Chroma:** vector store over the user's portfolio, used to ground proposals.
- **Next.js dashboard:** review jobs, edit drafts, approve.

## Planned flow

```mermaid
flowchart LR
    A[Capture<br/>extension / email] --> B[Parse]
    B --> C[Score]
    C --> D[Red-flag check]
    D --> E[Proposal writer]
    E --> F[Critic]
    F --> G[Human approval]
    F -- needs work --> E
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
