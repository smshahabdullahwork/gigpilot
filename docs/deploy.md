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

## Without Docker

Backend (needs [uv](https://docs.astral.sh/uv/)):

```bash
cd backend
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Dashboard (Node 20+):

```bash
cd web
npm ci
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build
npm start
```

`NEXT_PUBLIC_API_URL` is baked in at build time, so rebuild the dashboard if the API address changes.

For a database managed by Alembic, set `DB_AUTO_CREATE=false` and run `uv run alembic upgrade head` before starting the API.

## Ports and the dashboard address

If port 8000 or 3000 is taken, set `API_PORT` / `WEB_PORT` for Compose. The dashboard calls the API at `localhost:8000`, so if you move the API port, rebuild the web image with a matching `NEXT_PUBLIC_API_URL`.

## Optional integrations

All are off by default and need no setup for the demo.

| Feature | Settings |
| --- | --- |
| Gmail job alerts | `GMAIL_ENABLED`, `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN` |
| Telegram alerts | `TELEGRAM_ENABLED`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `NOTIFY_MIN_SCORE` |
| Real embeddings | `EMBEDDING_PROVIDER` (`gemini` or `openai`), `EMBEDDING_MODEL` |
| Cost tracking | `LLM_PRICES`, `LLM_CACHE_ENABLED`, `LLM_CACHE_TTL_HOURS` |
| PKR analytics | `PKR_RATES`, `CONNECT_PRICE_USD` |

The Gmail consent flow is done once outside the app; put the resulting refresh token in `.env`.

## Keeping it private

There is no login. Bind the API to `127.0.0.1` (the default for local runs) or put it behind a VPN or a reverse proxy with authentication before exposing it. Never publish port 8000 or 3000 to the open internet.

## Backups

Everything lives in the `gigpilot-data` volume (or `DATABASE_URL` and `CHROMA_PATH` when running locally). Copy the SQLite file and the Chroma folder to back up. The Chroma index can always be rebuilt by re-uploading your CV and notes.

## Updating

```bash
git pull
docker compose up --build
```

Without Docker, run `uv sync` in `backend/`, then `alembic upgrade head` if you use migrations.
