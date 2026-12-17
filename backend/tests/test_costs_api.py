from app.models import LLMCall


def test_defaults_to_a_week(client):
    body = client.get("/costs/daily").json()
    assert len(body["days"]) == 7
    assert body["total_cost_usd"] == 0 and body["today_cost_usd"] == 0


def test_reports_logged_calls(client, db):
    db.add(LLMCall(model="m", prompt_tokens=10, completion_tokens=5, cost_usd=0.02))
    db.add(LLMCall(model="m", cached=True))
    db.commit()
    body = client.get("/costs/daily", params={"days": 3}).json()
    assert len(body["days"]) == 3
    assert body["total_calls"] == 2 and body["total_cached_calls"] == 1
    assert body["today_cost_usd"] == 0.02
    assert body["days"][-1]["prompt_tokens"] == 10


def test_days_is_validated(client):
    assert client.get("/costs/daily", params={"days": 0}).status_code == 422
    assert client.get("/costs/daily", params={"days": 91}).status_code == 422
