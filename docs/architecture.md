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

Only the backend skeleton exists so far (Day 1).
