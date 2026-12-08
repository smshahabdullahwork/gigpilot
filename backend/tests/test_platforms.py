import pytest

from app.ingest.platforms import Platform, platform_from_url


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
