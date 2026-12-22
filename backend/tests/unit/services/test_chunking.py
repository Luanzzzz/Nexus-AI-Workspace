import pytest

from app.services.chunking import chunk_text, estimate_tokens


def test_empty_and_short_text():
    assert chunk_text("") == []
    assert chunk_text("texto curto") == ["texto curto"]
    assert estimate_tokens("abcdef") == 2


def test_long_text_preserves_order_and_overlap():
    text = "abcdefghij" * 30
    chunks = chunk_text(text, size=20, overlap=5)
    assert len(chunks) > 1
    assert all(estimate_tokens(chunk) <= 20 for chunk in chunks)
    assert all(a[-15:] == b[:15] for a, b in zip(chunks, chunks[1:]))
    assert chunks[0] + "".join(chunk[15:] for chunk in chunks[1:]) == text


def test_prefers_paragraph_boundary():
    text = "a" * 35 + "\n\n" + "b" * 100
    assert chunk_text(text, size=20, overlap=5)[0].endswith("\n\n")


@pytest.mark.parametrize("size,overlap", [(0, 0), (10, -1), (10, 10)])
def test_invalid_parameters(size, overlap):
    with pytest.raises(ValueError):
        chunk_text("texto", size=size, overlap=overlap)
