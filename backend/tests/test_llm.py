import pytest

from app.llm import FakeProvider, LLMClient, LLMError


def test_fake_provider_returns_scripted_responses():
    fake = FakeProvider(["a", "b"])
    c = LLMClient("fake", "m", fake=fake)
    assert c.complete("hi", system="sys").text == "a"
    assert c.complete("again").text == "b"
    assert fake.calls[0][0]["role"] == "system"
    assert c.complete("x").model == "fake/m"


def test_default_fake_provider():
    assert LLMClient("fake", "m").complete("x").text == "fake response"


def test_retries_then_succeeds():
    attempts = {"n": 0}

    def flaky(_m):
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise RuntimeError("boom")
        return "ok"

    c = LLMClient("fake", "m", fake=FakeProvider(flaky), retry_wait_min=0)
    assert c.complete("p").text == "ok"
    assert attempts["n"] == 3


def test_raises_llm_error_after_retries():
    def bad(_m):
        raise RuntimeError("down")

    c = LLMClient("fake", "m", fake=FakeProvider(bad), max_retries=2, retry_wait_min=0)
    with pytest.raises(LLMError):
        c.complete("p")


def test_litellm_path(monkeypatch):
    import litellm

    class _M:
        content = "real"

    class _C:
        message = _M()

    class _R:
        choices = [_C()]

    seen = {}

    def fake_completion(**kw):
        seen.update(kw)
        return _R()

    monkeypatch.setattr(litellm, "completion", fake_completion)
    c = LLMClient("gemini", "flash", timeout=5)
    assert c.complete("p").text == "real"
    assert seen["model"] == "gemini/flash" and seen["timeout"] == 5


def test_get_llm_client_uses_settings(monkeypatch):
    from app.llm import get_llm_client

    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("LLM_MODEL", "x")
    assert get_llm_client().model_name == "fake/x"
