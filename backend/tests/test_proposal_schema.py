import pytest
from pydantic import ValidationError

from app.proposals.schema import Length, ProposalDraft, ProposalOptions, Tone


def test_defaults():
    options = ProposalOptions()
    assert options.tone == Tone.PROFESSIONAL
    assert options.length == Length.MEDIUM


def test_brief_is_optional_and_capped():
    assert ProposalOptions().brief is None
    assert ProposalOptions(brief="mera FastAPI ka tajurba likho").brief
    with pytest.raises(ValidationError):
        ProposalOptions(brief="x" * 2001)


def test_longer_lengths_allow_more_words():
    assert Length.SHORT.max_words < Length.MEDIUM.max_words < Length.LONG.max_words


def test_body_joins_parts_in_order():
    draft = ProposalDraft(hook="H", proof="P", plan="L", question="Q")
    assert draft.body == "H\n\nP\n\nL\n\nQ"
