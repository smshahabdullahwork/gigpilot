import json

from app.config import Settings
from app.llm import get_llm_client
from app.proposals.prompt import SYSTEM_PROMPT


def test_demo_mode_client_answers_without_a_provider(engine):
    client = get_llm_client(Settings(_env_file=None, demo_mode=True, llm_provider="gemini"), engine)
    assert client.model_name == "fake/demo"
    reply = client.complete("Job posting", system=SYSTEM_PROMPT)
    assert set(json.loads(reply.text)) == {"hook", "proof", "plan", "question"}
    assert reply.usage.cost_usd == 0


def test_normal_mode_keeps_the_configured_provider(engine):
    client = get_llm_client(Settings(_env_file=None, llm_provider="groq", llm_model="m"), engine)
    assert client.model_name == "groq/m"
    assert client.fake is None
