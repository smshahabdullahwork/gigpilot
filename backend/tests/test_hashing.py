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
