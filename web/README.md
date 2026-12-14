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
