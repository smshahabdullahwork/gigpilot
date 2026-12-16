# Web

Next.js 15 + Tailwind dashboard for GigPilot.

```bash
cp .env.example .env.local   # points at the backend, default http://localhost:8000
npm install
npm run dev                  # http://localhost:3000
npm test                     # vitest
npm run lint && npm run build
```

The job list is server-rendered from `GET /jobs`. Search, platform and sort go to the API;
the minimum score and "hide high red flags" filters are applied on the fetched page.

Each job card links to /jobs/[id]: score breakdown bars with reasons, red flags (worst first), parsed fields, and a proposal editor that saves hand edits (PATCH /jobs/{id}/proposals/{pid}) or regenerates a draft with a chosen tone and length.

/queue is the approval queue: tabs per proposal status (draft, approved, sent, replied, hired, lost), buttons for the transitions the API allows (POST /jobs/{id}/proposals/{pid}/status, 409 otherwise) and a copy-to-clipboard button. A proposal can only be sent after it is approved.

/analytics shows reply and win rates (overall and per niche), monthly earnings in PKR and the return on connects, with a period filter. It is fed by the queue: sent proposals ask for connects spent, hired ones also ask what they paid. Charts are plain CSS, no chart library.
