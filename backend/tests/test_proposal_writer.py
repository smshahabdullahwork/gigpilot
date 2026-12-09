import json

import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.proposals.schema import ProposalOptions
from app.proposals.writer import ProposalError, write_proposal

GOOD = {"hook": " Your booking API ", "proof": "P", "plan": "L", "question": "Q?"}


def _client(reply: str) -> tuple[LLMClient, FakeProvider]:
    fake = FakeProvider([reply])
    return LLMClient("fake", "m", fake=fake, max_retries=1), fake


def test_writes_four_parts_and_trims():
    client, fake = _client(json.dumps(GOOD))
    draft = write_proposal("API", "Need an API", [], ProposalOptions(), client)
    assert draft.hook == "Your booking API"
    assert draft.question == "Q?"
    assert "Need an API" in fake.calls[0][1]["content"]


def test_accepts_fenced_json():
    client, _ = _client("Sure!\n```json\n" + json.dumps(GOOD) + "\n```")
    assert write_proposal(None, "t", [], ProposalOptions(), client).plan == "L"


def test_missing_part_is_an_error():
    client, _ = _client(json.dumps({"hook": "h", "proof": "p"}))
    with pytest.raises(ProposalError, match="plan, question"):
        write_proposal(None, "t", [], ProposalOptions(), client)


def test_blank_part_counts_as_missing():
    client, _ = _client(json.dumps({**GOOD, "proof": "  "}))
    with pytest.raises(ProposalError, match="proof"):
        write_proposal(None, "t", [], ProposalOptions(), client)


def test_non_json_reply_is_an_error():
    client, _ = _client("I cannot do that")
    with pytest.raises(ProposalError):
        write_proposal(None, "t", [], ProposalOptions(), client)
