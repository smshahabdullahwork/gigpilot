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
