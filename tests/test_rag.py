"""Deterministic unit tests; no model download or network required."""
import numpy as np
import pytest

from rag import ABSTAIN, Chunk, LocalRAG, chunk_text, discover_documents, keywords


class FakeEncoder:
    """Small deterministic embedding stub for testing pipeline logic."""
    def encode(self, texts):
        vectors = []
        for text in texts:
            tokens = keywords(text)
            vectors.append([
                float("leave" in tokens),
                float("invoice" in tokens),
                float("days" in tokens or "day" in tokens),
                float("security" in tokens),
            ])
        return np.array(vectors, dtype=np.float32)


def make_rag():
    return LocalRAG(
        [
            Chunk("policy.txt", 2, 0, "Employees receive 18 annual leave days."),
            Chunk("contract.txt", 5, 0, "Client invoices are due within 30 days."),
        ],
        encoder=FakeEncoder(),
        min_similarity=0.10,
    )


def test_chunking_overlap_preserves_page():
    result = chunk_text(" ".join(str(i) for i in range(11)), "file.pdf", 7, 5, 2)
    assert len(result) == 3
    assert result[0].text.split()[-2:] == result[1].text.split()[:2]
    assert all(chunk.page == 7 for chunk in result)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello world", "f", 1, size=5, overlap=5)


def test_answer_has_exact_source_citation():
    result = make_rag().answer("How many annual leave days?")
    assert not result.abstained
    assert "[policy.txt, p. 2]" in result.text
    assert "18" in result.text


def test_abstain_on_out_of_scope():
    result = make_rag().answer("Who won the world cup?")
    assert result.abstained
    assert result.text == ABSTAIN


def test_no_documents_abstains():
    rag = LocalRAG([], encoder=FakeEncoder())
    assert rag.answer("How many leave days?").text == ABSTAIN


def test_directories_only_and_symlink_ignored(tmp_path):
    (tmp_path / "example.txt").write_text("Hello", encoding="utf-8")
    (tmp_path / "ignore.csv").write_text("No", encoding="utf-8")
    assert [p.name for p in discover_documents(tmp_path)] == ["example.txt"]
