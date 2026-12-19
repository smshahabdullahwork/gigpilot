# Deploy guide

GigPilot is a single-user tool. It stores your portfolio and proposals, so run it on your own machine or a small private server.

## Docker (recommended)

```bash
docker compose up --build
```

This starts the API on port 8000 and the dashboard on port 3000. Data (SQLite file and Chroma index) lives in the `gigpilot-data` volume, so it survives restarts.

Demo mode is on by default: a built-in fake LLM answers every request and a fresh database is filled with sample jobs. To use a real provider, create a `.env` file next to `docker-compose.yml`:

```
DEMO_MODE=false
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.0-flash
GEMINI_API_KEY=your-key
```

Then run `docker compose up --build` again. Every setting is documented in `.env.example`.
