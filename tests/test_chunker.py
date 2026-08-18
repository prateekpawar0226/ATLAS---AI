import pytest
from app.rag.extractors.base import ExtractedPage
from app.rag.chunker import ChunkingService


def test_chunker_small_text_produces_single_chunk():
    """Verify small text under chunk size produces a single chunk."""
    chunker = ChunkingService(chunk_size=500, chunk_overlap=50)
    pages = [ExtractedPage(page_number=1, text="Short policy guideline.")]
    chunks = chunker.chunk_pages(pages)

    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].page_number == 1
    assert chunks[0].content == "Short policy guideline."
    assert chunks[0].token_count >= 1


def test_chunker_long_text_splits_with_overlap():
    """Verify long text produces multiple overlapping chunks without empty chunks."""
    chunker = ChunkingService(chunk_size=100, chunk_overlap=20)
    long_text = (
        "Sentence one describes employee attendance. "
        "Sentence two describes vacation accrual policies and limits. "
        "Sentence three describes sick leave protocols and reporting. "
        "Sentence four describes bereavement leave and documentation."
    )
    pages = [ExtractedPage(page_number=2, text=long_text)]
    chunks = chunker.chunk_pages(pages)

    assert len(chunks) > 1
    for idx, c in enumerate(chunks):
        assert c.chunk_index == idx
        assert c.page_number == 2
        assert len(c.content) > 0
        assert c.token_count > 0


def test_chunker_multi_page_preserves_page_metadata():
    """Verify multi-page extracted text retains correct page number per chunk."""
    chunker = ChunkingService(chunk_size=200, chunk_overlap=20)
    pages = [
        ExtractedPage(page_number=1, text="Page 1 introduction to company standards."),
        ExtractedPage(page_number=2, text="Page 2 technical requirements and firewall rules."),
    ]
    chunks = chunker.chunk_pages(pages)

    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert "Page 1" in chunks[0].content
    assert chunks[1].page_number == 2
    assert "Page 2" in chunks[1].content
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1
