import pytest

from app.profile.chunking import chunk_text


def test_short_text_is_one_chunk():
    assert chunk_text("Hello world.") == ["Hello world."]


def test_empty_text_gives_no_chunks():
    assert chunk_text("  \n\n ") == []


def test_text_without_sentence_breaks_is_hard_split_within_limit():
    chunks = chunk_text("x" * 2500, max_chars=1000, overlap=100)
    assert len(chunks) >= 3
    assert all(len(c) <= 1000 for c in chunks)


def test_paragraphs_are_packed_up_to_limit():
    text = "\n\n".join(["a" * 300, "b" * 300, "c" * 300])
    chunks = chunk_text(text, max_chars=700, overlap=50)
    assert len(chunks) == 2
    assert all(len(c) <= 700 for c in chunks)


def test_long_paragraph_splits_on_sentences_within_limit():
    text = " ".join(f"Sentence number {i} is here." for i in range(100))
    chunks = chunk_text(text, max_chars=200, overlap=30)
    assert len(chunks) > 5
    assert all(len(c) <= 200 for c in chunks)
    assert "Sentence number 99 is here." in chunks[-1]


def test_unbroken_text_is_hard_split():
    chunks = chunk_text("x" * 1000, max_chars=300, overlap=50)
    assert all(len(c) <= 300 for c in chunks)
    assert sum(len(c) for c in chunks) >= 1000


def test_overlap_must_be_smaller_than_max():
    with pytest.raises(ValueError):
        chunk_text("text", max_chars=10, overlap=10)
