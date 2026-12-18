from app.config import Settings, get_settings


def test_defaults(monkeypatch):
    for key in ("ENV", "LLM_PROVIDER", "DATABASE_URL"):
        monkeypatch.delenv(key, raising=False)
    s = Settings(_env_file=None)
    assert s.app_name == "GigPilot"
    assert s.llm_provider == "gemini"
    assert s.database_url == "sqlite:///./gigpilot.db"
    assert s.gemini_api_key is None


def test_env_overrides(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    s = Settings(_env_file=None)
    assert s.llm_provider == "groq"
    assert s.log_level == "DEBUG"
    assert s.groq_api_key == "test-key"


def test_refine_defaults_and_overrides(monkeypatch):
    for key in ("REFINE_PROPOSALS", "MAX_REVISIONS", "CRITIC_PASS_SCORE"):
        monkeypatch.delenv(key, raising=False)
    s = Settings(_env_file=None)
    assert (s.refine_proposals, s.max_revisions, s.critic_pass_score) == (True, 2, 8.0)
    monkeypatch.setenv("REFINE_PROPOSALS", "false")
    monkeypatch.setenv("CRITIC_PASS_SCORE", "9.5")
    s = Settings(_env_file=None)
    assert s.refine_proposals is False and s.critic_pass_score == 9.5


def test_telegram_defaults_and_overrides(monkeypatch):
    for key in ("TELEGRAM_ENABLED", "TELEGRAM_BOT_TOKEN", "NOTIFY_MIN_SCORE"):
        monkeypatch.delenv(key, raising=False)
    s = Settings(_env_file=None)
    assert s.telegram_enabled is False and s.telegram_bot_token is None
    assert s.notify_min_score == 8.0
    monkeypatch.setenv("TELEGRAM_ENABLED", "true")
    monkeypatch.setenv("NOTIFY_MIN_SCORE", "7.5")
    s = Settings(_env_file=None)
    assert s.telegram_enabled is True and s.notify_min_score == 7.5


def test_llm_cost_and_cache_defaults(monkeypatch):
    for key in ("LLM_PRICES", "LLM_CACHE_ENABLED", "LLM_CACHE_TTL_HOURS"):
        monkeypatch.delenv(key, raising=False)
    s = Settings(_env_file=None)
    assert s.llm_cache_enabled is True and s.llm_cache_ttl_hours == 24
    assert s.llm_prices["gemini/gemini-2.0-flash"] == [0.10, 0.40]
    monkeypatch.setenv("LLM_PRICES", '{"openai/gpt-4o": [2.5, 10]}')
    assert Settings(_env_file=None).llm_prices == {"openai/gpt-4o": [2.5, 10]}


def test_demo_mode_defaults_off_and_can_be_enabled(monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    assert Settings(_env_file=None).demo_mode is False
    monkeypatch.setenv("DEMO_MODE", "true")
    assert Settings(_env_file=None).demo_mode is True


def test_get_settings_is_cached():
    assert get_settings() is get_settings()
