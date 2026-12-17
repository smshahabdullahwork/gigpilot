import pytest

from app.llm import FakeProvider, LLMClient, LLMError

PRICES = {"fake/m": [1_000_000.0, 2_000_000.0]}  # $1 per input token, $2 per output token


class MemoryCache:
    def __init__(self):
        self.store = {}

    def get(self, key):
        return self.store.get(key)

    def set(self, key, text):
        self.store[key] = text


def test_response_carries_estimated_usage_and_cost():
    client = LLMClient("fake", "m", fake=FakeProvider(["a" * 8]), prices=PRICES)
    resp = client.complete("p" * 12, system="s" * 4)
    assert resp.usage.prompt_tokens == 3 + 1 and resp.usage.completion_tokens == 2
    assert resp.usage.cost_usd == pytest.approx(4 * 1 + 2 * 2)
    assert resp.cached is False


def test_second_identical_call_is_served_from_cache():
    fake = FakeProvider(["first", "second"])
    client = LLMClient("fake", "m", fake=fake, cache=MemoryCache(), prices=PRICES)
    a = client.complete("same")
    b = client.complete("same")
    assert (a.text, b.text) == ("first", "first")
    assert b.cached is True and b.usage.cost_usd == 0
    assert len(fake.calls) == 1


def test_different_prompt_or_system_misses_the_cache():
    fake = FakeProvider(["1", "2", "3"])
    client = LLMClient("fake", "m", fake=fake, cache=MemoryCache())
    client.complete("a")
    client.complete("b")
    client.complete("a", system="x")
    assert len(fake.calls) == 3


def test_failures_are_not_cached():
    cache = MemoryCache()

    def bad(_m):
        raise RuntimeError("down")

    client = LLMClient("fake", "m", fake=FakeProvider(bad), max_retries=1, cache=cache)
    with pytest.raises(LLMError):
        client.complete("p")
    assert cache.store == {}


def test_recorder_sees_fresh_and_cached_calls():
    seen = []
    client = LLMClient(
        "fake", "m", cache=MemoryCache(), recorder=seen.append, fake=FakeProvider(["x"])
    )
    client.complete("p")
    client.complete("p")
    assert [r.cached for r in seen] == [False, True]


def test_recorder_errors_do_not_break_the_call():
    def boom(_response):
        raise RuntimeError("db down")

    client = LLMClient("fake", "m", recorder=boom)
    assert client.complete("p").text == "fake response"


def test_litellm_reported_usage_wins_over_estimate(monkeypatch):
    import litellm

    class Usage:
        prompt_tokens = 100
        completion_tokens = 7

    class Msg:
        content = "real"

    class Choice:
        message = Msg()

    class Resp:
        choices = [Choice()]
        usage = Usage()

    monkeypatch.setattr(litellm, "completion", lambda **kw: Resp())
    client = LLMClient("gemini", "flash", prices={"gemini/flash": [1_000_000.0, 0.0]})
    usage = client.complete("p").usage
    assert (usage.prompt_tokens, usage.completion_tokens) == (100, 7)
    assert usage.cost_usd == pytest.approx(100)
