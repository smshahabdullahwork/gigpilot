from app.ingest.hashing import content_hash, normalize_text


def test_normalize_text_folds_case_and_whitespace():
    assert normalize_text("  Need a\n\nFastAPI   DEV\t") == "need a fastapi dev"


def test_normalize_text_folds_unicode_forms():
    # Full-width letters and non-breaking spaces show up when copying from some pages.
    assert normalize_text("Ｐｙｔｈｏｎ dev") == "python dev"


def test_content_hash_is_stable_across_formatting():
    a = content_hash("Build a scraper\nBudget: $200")
    b = content_hash("  build a SCRAPER   budget: $200 ")
    assert a == b
    assert len(a) == 64


def test_content_hash_differs_for_different_jobs():
    assert content_hash("Build a scraper") != content_hash("Build a dashboard")


def test_content_hash_ignores_lines_that_change_between_views():
    first = "FastAPI backend\nPosted 2 hours ago\nProposals: 5 to 10\nBudget: $500"
    later = (
        "FastAPI backend\nPosted 1 day ago\nProposals: 20 to 50\n"
        "Last viewed by client: 3 hours ago\nInterviewing: 2\nBudget: $500"
    )
    assert content_hash(first) == content_hash(later)


def test_strip_volatile_lines_keeps_real_content():
    from app.ingest.hashing import strip_volatile_lines

    text = "Need proposals reviewed weekly\n34 applicants\n5 minutes ago"
    assert strip_volatile_lines(text).strip() == "Need proposals reviewed weekly"
