import pytest

from app.services.policy_chunking import chunk_policy_text

def test_empty_text_returns_empty_list():
    assert chunk_policy_text("") == []

def test_short_text_returns_one_chunk():
    text = "Applicants must provide proof of residence"

    assert chunk_policy_text(text) == [text]

def test_long_text_creates_multiple_chunks():
    text = "word " * 1000

    chunks = chunk_policy_text(text, chunk_size=500, overlap=100)

    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)

def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        chunk_policy_text("Some text", chunk_size=100, overlap=100)
    # try:
    #     chunk_policy_text("Some text", chunk_size=100, overlap=100)
    #     assert False, "Expected ValueError"
    # except ValueError:
    #     pass