import pytest

from app.ingest.platforms import Platform, detect_platform, platform_from_text, platform_from_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.upwork.com/jobs/~01abc", Platform.UPWORK),
        ("upwork.com/jobs/~01abc", Platform.UPWORK),
        ("https://pk.fiverr.com/briefs/123", Platform.FIVERR),
        ("https://www.linkedin.com/jobs/view/1", Platform.LINKEDIN),
        ("https://lnkd.in/abc", Platform.LINKEDIN),
        ("https://www.freelancer.com/projects/python/x", Platform.FREELANCER),
        ("https://www.peopleperhour.com/freelance-jobs/x", Platform.PEOPLEPERHOUR),
        ("https://jobs.example.com/1", Platform.OTHER),
        ("https://notupwork.com/jobs/1", Platform.OTHER),
        (None, None),
        ("", None),
    ],
)
def test_platform_from_url(url, expected):
    assert platform_from_url(url) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Send a proposal for: 6 Connects to submit. Payment method verified", Platform.UPWORK),
        ("Proposals: Less than 5\nActivity on this job", Platform.UPWORK),
        ("New buyer request on Fiverr: logo design", Platform.FIVERR),
        ("Easy Apply · 34 people clicked apply", Platform.LINKEDIN),
        ("Place a bid on this project", Platform.FREELANCER),
        ("Posted on PeoplePerHour", Platform.PEOPLEPERHOUR),
        ("Need a Django developer for a small fix", None),
    ],
)
def test_platform_from_text(text, expected):
    assert platform_from_text(text) == expected


def test_detect_platform_prefers_known_url_over_text():
    assert detect_platform("Easy Apply", "https://upwork.com/jobs/~01a") == Platform.UPWORK


def test_detect_platform_uses_text_when_url_is_unknown_or_missing():
    assert detect_platform("6 Connects to submit", "https://mail.google.com/x") == Platform.UPWORK
    assert detect_platform("Easy Apply") == Platform.LINKEDIN


def test_detect_platform_defaults_to_other():
    assert detect_platform("plain text") == Platform.OTHER
    assert detect_platform("plain text", "https://example.com") == Platform.OTHER
