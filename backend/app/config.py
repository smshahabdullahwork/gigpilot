from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "GigPilot"
    version: str = "0.1.0"
    env: Literal["dev", "prod"] = "dev"
    log_level: str = "INFO"

    llm_provider: str = "gemini"
    llm_model: str = "gemini-2.0-flash"
    gemini_api_key: str | None = None
    groq_api_key: str | None = None
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None

    # Demo mode swaps the LLM for a built-in fake so the app runs with no API key or network.
    demo_mode: bool = False

    # Cost tracking. USD per million tokens as [input, output], keyed by "provider/model".
    # Models not listed cost 0 (free tiers, the fake LLM). Set these to match your plan.
    llm_prices: dict[str, list[float]] = {"gemini/gemini-2.0-flash": [0.10, 0.40]}
    # Reuse the answer when the exact same prompt was asked recently.
    llm_cache_enabled: bool = True
    llm_cache_ttl_hours: int = 24

    # Use the LLM when parsing jobs. Off means regex-only parsing: free and offline.
    parse_with_llm: bool = True
    # What to parse when a new job is captured: nothing, the free regex pass, or regex + LLM.
    parse_on_ingest: Literal["off", "regex", "llm"] = "regex"

    # Critic + reviser pass over new proposal drafts. Revisions are capped at 2 in code.
    refine_proposals: bool = True
    max_revisions: int = 2
    critic_pass_score: float = 8.0

    # Portfolio search. "hash" is an offline keyword-style embedder; otherwise a LiteLLM
    # provider name (gemini, openai, ...) used with embedding_model.
    embedding_provider: str = "hash"
    embedding_model: str = "text-embedding-004"
    chroma_path: str = "./chroma"

    # Gmail job-alert polling. Needs OAuth credentials, so it is off by default.
    gmail_enabled: bool = False
    gmail_client_id: str | None = None
    gmail_client_secret: str | None = None
    gmail_refresh_token: str | None = None
    gmail_query: str = "newer_than:2d (from:upwork.com OR from:linkedin.com OR from:fiverr.com)"
    gmail_max_messages: int = 25

    # Analytics. Set the rates yourself: they are fixed values, not a live feed.
    pkr_rates: dict[str, float] = {"PKR": 1.0, "USD": 280.0, "GBP": 370.0, "EUR": 325.0}
    connect_price_usd: float = 0.15

    # Telegram alerts for strong jobs. Needs a bot token and chat id, so off by default.
    # The on/off switch can also be flipped at runtime from the settings API.
    telegram_enabled: bool = False
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    notify_min_score: float = 8.0

    database_url: str = "sqlite:///./gigpilot.db"
    # Create missing tables at startup. Handy for local SQLite; use Alembic in prod.
    db_auto_create: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
