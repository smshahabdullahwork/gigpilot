import pytest

from app.ingest.urls import normalize_url


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, None),
        ("   ", None),
        ("HTTP://WWW.Upwork.com/jobs/abc/", "https://upwork.com/jobs/abc"),
        ("upwork.com/jobs/abc", "https://upwork.com/jobs/abc"),
        ("https://upwork.com/jobs/abc#apply", "https://upwork.com/jobs/abc"),
        (
            "https://www.linkedin.com/jobs/view/123/?trk=feed&refId=xyz&utm_source=mail",
            "https://linkedin.com/jobs/view/123",
        ),
        ("https://example.com/a?b=2&a=1&fbclid=zz", "https://example.com/a?a=1&b=2"),
        ("https://example.com:8080/x", "https://example.com:8080/x"),
        ("https://example.com:443/x", "https://example.com/x"),
    ],
)
def test_normalize_url(raw, expected):
    assert normalize_url(raw) == expected


def test_same_job_from_two_links_compares_equal():
    a = normalize_url("https://www.upwork.com/jobs/~01abc?utm_campaign=x")
    b = normalize_url("upwork.com/jobs/~01abc/")
    assert a == b


@pytest.mark.parametrize(
    "raw",
    [
        "https://www.upwork.com/jobs/Senior-Python-Developer_~01ABC123/",
        "https://www.upwork.com/freelance-jobs/apply/Senior-Python-Developer_~01abc123/",
        "https://www.upwork.com/jobs/~01abc123?source=rss",
    ],
)
def test_upwork_links_collapse_to_job_id(raw):
    assert normalize_url(raw) == "https://upwork.com/jobs/~01abc123"


@pytest.mark.parametrize(
    "raw",
    [
        "https://www.linkedin.com/jobs/view/4012345678/",
        "https://www.linkedin.com/jobs/view/python-developer-at-acme-4012345678?trk=public",
        "https://www.linkedin.com/jobs/search/?currentJobId=4012345678&keywords=python",
        "https://www.linkedin.com/jobs/collections/recommended/?currentJobId=4012345678",
    ],
)
def test_linkedin_links_collapse_to_job_id(raw):
    assert normalize_url(raw) == "https://linkedin.com/jobs/view/4012345678"


def test_linkedin_search_without_job_keeps_query():
    assert (
        normalize_url("https://www.linkedin.com/jobs/search/?keywords=python")
        == "https://linkedin.com/jobs/search?keywords=python"
    )
